# SPDX-License-Identifier: GPL-3.0-only
"""Single-user, local-only HTTP interface for OpenCivil workspaces."""
from contextlib import asynccontextmanager, contextmanager
from decimal import Decimal
from pathlib import Path
from typing import Literal
import os
import sqlite3

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field, StrictStr
from starlette.middleware.trustedhost import TrustedHostMiddleware

import registers
from pricing import Pricing
from workspace import Workspace, rebar_balance
from calculation_registry import list_rules, evaluate
from unit_price_analysis import analyze_unit_price


class ProjectInput(BaseModel):
    name: str = Field(min_length=1, max_length=250)
    currency: str = Field(default="TRY", pattern=r"^[A-Z]{3}$")


class RegisterInput(BaseModel, extra="forbid"):
    values: list[StrictStr] = Field(min_length=1, max_length=20)
    entry: int | None = Field(default=None, strict=True, gt=0, le=2**63-1)
    revision: int | None = Field(default=None, strict=True, gt=0, le=2**63-1)


class ItemInput(BaseModel):
    code: str = Field(min_length=1, max_length=100)
    description: str = Field(max_length=2000)
    unit: str = Field(min_length=1, max_length=40)


class DescriptionInput(BaseModel):
    description: str = Field(max_length=2000)


class PriceInput(BaseModel):
    kind: Literal["contract", "estimate", "new", "revised"]
    amount: StrictStr = Field(max_length=40)
    source: str = Field(min_length=1, max_length=500)


class EstimateInput(BaseModel):
    name: str = Field(min_length=1, max_length=250)


class LineInput(BaseModel):
    price_id: int = Field(gt=0, strict=True)
    quantity: StrictStr = Field(max_length=40)


class RebarInput(BaseModel):
    opening: StrictStr = Field(max_length=40)
    received: StrictStr = Field(max_length=40)
    installed: StrictStr = Field(max_length=40)
    closing: StrictStr = Field(max_length=40)
    returned: StrictStr = Field(default="0", max_length=40)
    reusable: StrictStr = Field(default="0", max_length=40)


class RateInput(BaseModel, extra="forbid"):
    category: Literal["material", "labor", "equipment", "transport", "other"]
    code: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=2000)
    unit: str = Field(min_length=1, max_length=40)
    source: str = Field(min_length=1, max_length=500)
    rate: StrictStr = Field(max_length=40)


class ResourceLine(RateInput):
    coefficient: StrictStr = Field(max_length=40)


class RateUse(BaseModel, extra="forbid"):
    rate_id: int = Field(gt=0, strict=True, le=2**63-1)
    coefficient: StrictStr = Field(max_length=40)


class RevisionInput(BaseModel, extra="forbid"):
    rows: list[RateUse] = Field(min_length=1, max_length=500)
    markup_pct: StrictStr = Field(max_length=40)


class UnitPriceAnalysisInput(BaseModel):
    rows: list[ResourceLine] = Field(min_length=1, max_length=500)
    markup_pct: StrictStr = Field(max_length=40)


class RuleInput(BaseModel):
    inputs: dict[str, StrictStr] = Field(max_length=20)


class CalculationInput(RuleInput):
    code: str = Field(max_length=50)
    version: str = Field(max_length=30)
    reference_id: int | None = Field(default=None, gt=0, strict=True)


class ReferenceInput(BaseModel):
    title: str = Field(min_length=1, max_length=250)
    edition: str = Field(min_length=1, max_length=100)
    locator: str = Field(min_length=1, max_length=200)


def exact(value):
    return jsonable_encoder(value, custom_encoder={Decimal: lambda v: format(v, "f")})


def create_app(database_path=None, *, allowed_hosts=("localhost", "127.0.0.1", "[::1]")):
    path = Path(database_path or os.environ.get(
        "OPENCIVIL_DB", str(Path.home() / ".opencivil" / "workspace.sqlite")
    )).expanduser().resolve()

    @asynccontextmanager
    async def lifespan(app):
        path.parent.mkdir(parents=True, exist_ok=True)
        w = Workspace(path)
        w.close()
        yield

    app = FastAPI(title="OpenCivil Local Workspace", version="0.2.1-alpha", lifespan=lifespan,
                  docs_url=None, redoc_url=None)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=list(allowed_hosts))

    @app.middleware("http")
    async def local_origin(request: Request, call_next):
        # No cross-origin browser access. The future UI will use this same origin.
        origin = request.headers.get("origin")
        expected = str(request.base_url).rstrip("/")
        if origin is not None and origin != expected:
            return JSONResponse(status_code=403, content={"detail": "Cross-origin access is disabled"})
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(ValueError)
    async def invalid_value(request, exc):
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(sqlite3.IntegrityError)
    async def constraint_error(request, exc):
        return JSONResponse(status_code=409, content={"detail": "Duplicate or invalid project reference"})

    @contextmanager
    def workspace():
        w = Workspace(path)
        try:
            yield w
        finally:
            w.close()

    def query(w, sql, params=()):
        return [dict(row) for row in w.db.execute(sql, params)]

    def project_exists(w, project):
        if not w.db.execute("SELECT 1 FROM projects WHERE id=?", (project,)).fetchone():
            raise ValueError("Unknown project")

    studio_dir = Path(__file__).resolve().with_name("studio")
    studio_headers = {
        "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "no-referrer",
    }

    @app.get("/", include_in_schema=False)
    def studio():
        return FileResponse(studio_dir / "index.html", media_type="text/html", headers=studio_headers)

    @app.get("/studio/style.css", include_in_schema=False)
    def studio_css():
        return FileResponse(studio_dir / "style.css", media_type="text/css", headers=studio_headers)

    @app.get("/studio/app.js", include_in_schema=False)
    def studio_js():
        return FileResponse(studio_dir / "app.js", media_type="text/javascript", headers=studio_headers)

    @app.get("/studio/pricing.js", include_in_schema=False)
    def pricing_js():
        return FileResponse(studio_dir / "pricing.js", media_type="text/javascript", headers=studio_headers)

    @app.get("/api/projects/{project}/rates")
    def rates(project: int):
        with workspace() as w:
            project_exists(w, project)
            return Pricing(w, project).rates()

    @app.post("/api/projects/{project}/rates", status_code=201)
    def add_rate(project: int, data: RateInput):
        with workspace() as w:
            return {"id": Pricing(w, project).add_rate(**data.model_dump())}

    @app.get("/api/projects/{project}/items/{item}/analyses")
    def revisions(project: int, item: int):
        with workspace() as w:
            return Pricing(w, project).revisions(item)

    @app.post("/api/projects/{project}/items/{item}/analyses", status_code=201)
    def save_revision(project: int, item: int, data: RevisionInput):
        with workspace() as w:
            return Pricing(w, project).save(item, **data.model_dump())

    @app.post("/api/projects/{project}/analyses/{analysis}/proposal", status_code=201)
    def propose(project: int, analysis: int):
        with workspace() as w:
            return {"id": Pricing(w, project).propose(analysis)}

    @app.get("/studio/registers.js", include_in_schema=False)
    def register_js():
        return FileResponse(studio_dir / "registers.js", media_type="text/javascript", headers=studio_headers)

    @app.get("/api/registers")
    def register_templates():
        return registers.TEMPLATES

    @app.get("/api/projects/{project}/registers/{key}")
    def register_rows(project: int, key: str):
        with workspace() as w:
            project_exists(w, project)
            return registers.listing(w, project, key)

    @app.post("/api/projects/{project}/registers/{key}", status_code=201)
    def register_save(project: int, key: str, data: RegisterInput):
        with workspace() as w:
            project_exists(w, project)
            return registers.save(w, project, key, **data.model_dump())

    @app.get("/api/health")
    def health():
        return {"status": "ok", "mode": "local-single-user"}

    @app.get("/api/projects")
    def projects():
        with workspace() as w:
            return query(w, "SELECT id,name,currency,created_at FROM projects ORDER BY id")

    @app.post("/api/projects", status_code=201)
    def create_project(data: ProjectInput):
        with workspace() as w:
            return {"id": w.create_project(data.name, data.currency)}

    @app.get("/api/projects/{project}/items")
    def items(project: int):
        with workspace() as w:
            project_exists(w, project)
            return query(w, "SELECT id,code,description,unit FROM work_items WHERE project_id=? ORDER BY code", (project,))

    @app.post("/api/projects/{project}/items", status_code=201)
    def add_item(project: int, data: ItemInput):
        with workspace() as w:
            return {"id": w.add_item(project, data.code, data.description, data.unit)}

    @app.patch("/api/projects/{project}/items/{item}")
    def edit_item(project: int, item: int, data: DescriptionInput):
        with workspace() as w:
            w.update_item(project, item, data.description)
            return {"id": item}

    @app.get("/api/projects/{project}/price-options")
    def price_options(project: int):
        with workspace() as w:
            project_exists(w, project)
            return query(w, """SELECT item_id,id,kind,version,amount FROM price_versions
                               WHERE project_id=? ORDER BY item_id,kind,version DESC""", (project,))

    @app.get("/api/projects/{project}/items/{item}/prices")
    def prices(project: int, item: int):
        with workspace() as w:
            project_exists(w, project)
            return query(w, "SELECT id,kind,version,amount,source,created_at FROM price_versions WHERE project_id=? AND item_id=? ORDER BY kind,version DESC", (project,item))

    @app.post("/api/projects/{project}/items/{item}/prices", status_code=201)
    def add_price(project: int, item: int, data: PriceInput):
        with workspace() as w:
            return {"id": w.add_price(project, item, data.kind, data.amount, data.source)}

    @app.get("/api/projects/{project}/estimates")
    def estimates(project: int):
        with workspace() as w:
            project_exists(w, project)
            return query(w, "SELECT id,name FROM estimates WHERE project_id=? ORDER BY id", (project,))

    @app.post("/api/projects/{project}/estimates", status_code=201)
    def create_estimate(project: int, data: EstimateInput):
        with workspace() as w:
            return {"id": w.create_estimate(project, data.name)}

    @app.get("/api/projects/{project}/estimates/{estimate}/lines")
    def lines(project: int, estimate: int):
        with workspace() as w:
            return exact(w.estimate_rows(project, estimate))

    @app.put("/api/projects/{project}/estimates/{estimate}/lines/{item}")
    def set_line(project: int, estimate: int, item: int, data: LineInput):
        with workspace() as w:
            w.set_quantity(project, estimate, item, data.price_id, data.quantity)
            return {"item_id": item}

    @app.get("/api/projects/{project}/comparison")
    def comparison(project: int, a: int, b: int):
        with workspace() as w:
            return exact(w.compare(project, a, b))

    @app.post("/api/calculations/unit-price-analysis")
    def unit_price_analysis(data: UnitPriceAnalysisInput):
        return analyze_unit_price([row.model_dump() for row in data.rows], data.markup_pct)

    @app.get("/api/rules")
    def rules():
        return list_rules()

    @app.post("/api/rules/{code}/{version}/evaluate")
    def evaluate_rule(code: str, version: str, data: RuleInput):
        return evaluate(code, version, data.inputs)

    @app.get("/api/projects/{project}/references")
    def references(project: int):
        with workspace() as w:
            project_exists(w, project)
            return w.references(project)

    @app.post("/api/projects/{project}/references", status_code=201)
    def add_reference(project: int, data: ReferenceInput):
        with workspace() as w:
            project_exists(w, project)
            return {"id": w.add_reference(project, **data.model_dump())}

    @app.get("/api/projects/{project}/calculations")
    def calculations(project: int):
        with workspace() as w:
            project_exists(w, project)
            return w.calculations(project)

    @app.post("/api/projects/{project}/calculations", status_code=201)
    def record_calculation(project: int, data: CalculationInput):
        with workspace() as w:
            project_exists(w, project)
            return w.record_calculation(project, **data.model_dump())

    @app.post("/api/calculations/rebar-balance")
    def rebar(data: RebarInput):
        return exact(rebar_balance(**data.model_dump()))

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8765)
