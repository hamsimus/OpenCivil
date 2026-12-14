# SPDX-License-Identifier: GPL-3.0-only
"""Offline project data service; no telemetry or network calls."""
from decimal import Decimal, localcontext
from calculation_registry import decimal_value, decimal_text, line_total, evaluate
from pathlib import Path
import json
import sqlite3


def rebar_balance(opening, received, installed, closing, returned=0, reusable=0):
    """Mass reconciliation in kg. Closing excludes separately recorded reusable stock.

    A positive residual is unexplained loss, not verified cutting waste.
    Rate denominator: consumed material after closing stock and returns.
    """
    opening, received, installed, closing, returned, reusable = map(
        decimal_value, (opening, received, installed, closing, returned, reusable))
    available = opening + received
    consumed = available - closing - returned - reusable
    residual = consumed - installed
    return {
        "available_kg": available,
        "consumed_kg": consumed,
        "residual_kg": residual,
        "residual_pct": residual / consumed * 100 if consumed > 0 else None,
        "needs_reconciliation": consumed < 0 or residual < 0,
    }


class Workspace:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        version = self.db.execute("PRAGMA user_version").fetchone()[0]
        root = Path(__file__).parent
        scripts = [root / "schema.sql", root / "migrations/002_calculations.sql",
                   root / "migrations/003_pricing.sql", root / "migrations/004_registers.sql"]
        try:
            if not 0 <= version <= len(scripts):
                raise ValueError("Unsupported workspace schema version")
            if version < len(scripts):
                sql = "\n".join(p.read_text(encoding="utf-8") for p in scripts[version:])
                self.db.executescript("BEGIN IMMEDIATE;\n" + sql + "\nCOMMIT;")
        except Exception:
            self.db.close()
            raise

    def close(self):
        self.db.close()

    def _insert(self, sql, args):
        return self.db.execute(sql, args).lastrowid

    def _audit(self, project, entity, entity_id, action, details):
        self.db.execute(
            "INSERT INTO audit_events(project_id,entity,entity_id,action,details) VALUES(?,?,?,?,?)",
            (project, entity, entity_id, action, json.dumps(details, ensure_ascii=False)))

    def create_project(self, name, currency="TRY"):
        with self.db:
            return self._insert("INSERT INTO projects(name,currency) VALUES(?,?)",
                                (name.strip(), currency.upper()))

    def add_item(self, project, code, description, unit):
        with self.db:
            item = self._insert("INSERT INTO work_items(project_id,code,description,unit) VALUES(?,?,?,?)",
                                (project, code.strip(), description, unit.strip()))
            self._audit(project, "item", item, "create", {"code": code})
            return item

    def update_item(self, project, item, description):
        with self.db:
            before = self.db.execute("SELECT description FROM work_items WHERE project_id=? AND id=?", (project,item)).fetchone()
            if before is None:
                raise ValueError("Unknown work item")
            self.db.execute("UPDATE work_items SET description=? WHERE project_id=? AND id=?", (description,project,item))
            self._audit(project,"item",item,"update",{"before":before[0],"after":description})

    def add_price(self, project, item, kind, amount, source):
        amount = decimal_text(amount)
        with self.db:
            # Serialize version allocation with the SQLite write lock.
            self.db.execute("BEGIN IMMEDIATE")
            return self._insert_price(project, item, kind, amount, source)

    def _insert_price(self, project, item, kind, amount, source):
        version = self.db.execute(
            "SELECT COALESCE(MAX(version),0)+1 FROM price_versions WHERE item_id=? AND kind=?",
            (item, kind)).fetchone()[0]
        price = self._insert(
            "INSERT INTO price_versions(project_id,item_id,kind,version,amount,source) VALUES(?,?,?,?,?,?)",
            (project,item,kind,version,amount,source))
        self._audit(project,"price",price,"create",{"kind":kind,"version":version,"amount":amount})
        return price

    def create_estimate(self, project, name):
        with self.db:
            return self._insert("INSERT INTO estimates(project_id,name) VALUES(?,?)", (project,name.strip()))

    def set_quantity(self, project, estimate, item, price, quantity):
        quantity = decimal_text(quantity)
        with self.db:
            previous = self.db.execute("SELECT price_id,quantity FROM estimate_lines WHERE estimate_id=? AND item_id=? AND project_id=?", (estimate,item,project)).fetchone()
            cursor = self.db.execute(
                """INSERT INTO estimate_lines(project_id,estimate_id,item_id,price_id,quantity) VALUES(?,?,?,?,?)
                ON CONFLICT(estimate_id,item_id) DO UPDATE SET price_id=excluded.price_id, quantity=excluded.quantity
                WHERE estimate_lines.project_id=excluded.project_id""",
                (project,estimate,item,price,quantity))
            if cursor.rowcount != 1:
                raise ValueError("Estimate does not belong to this project")
            self._audit(project,"estimate",estimate,"set_line",{"item":item,"before":dict(previous) if previous else None,"price":price,"quantity":quantity})

    def estimate_rows(self, project, estimate):
        if self.db.execute("SELECT 1 FROM estimates WHERE project_id=? AND id=?", (project,estimate)).fetchone() is None:
            raise ValueError("Unknown estimate")
        rows = self.db.execute(
            """SELECT w.id,w.code,w.description,w.unit,e.quantity,p.amount,p.id AS price_id,p.kind,p.version
            FROM estimate_lines e JOIN work_items w ON w.id=e.item_id
            JOIN price_versions p ON p.id=e.price_id
            WHERE e.project_id=? AND e.estimate_id=? ORDER BY w.code""", (project,estimate))
        return [dict(row, total=line_total(row["quantity"],row["amount"])) for row in rows]

    def compare(self, project, estimate_a, estimate_b):
        a = {r["id"]:r for r in self.estimate_rows(project,estimate_a)}
        b = {r["id"]:r for r in self.estimate_rows(project,estimate_b)}
        result = []
        for item in sorted(a.keys() | b.keys(), key=lambda i:(a.get(i) or b[i])["code"]):
            x,y = a.get(item),b.get(item)
            ta,tb = x["total"] if x else Decimal(0),y["total"] if y else Decimal(0)
            with localcontext() as ctx:
                ctx.prec = 40
                difference = ta - tb
                quantity_delta = (Decimal(x["quantity"]) if x else 0) - (Decimal(y["quantity"]) if y else 0)
            result.append({"code":(x or y)["code"],"unit":(x or y)["unit"],
                           "a":x,"b":y,"total_a":ta,"total_b":tb,"difference_a_minus_b":difference,
                           "quantity_a_minus_b":quantity_delta})
        return result

    def add_reference(self, project, title, edition, locator):
        # Bibliographic metadata only. No source text, attachment or file import.
        with self.db:
            return self._insert(
                "INSERT INTO reference_records(project_id,title,edition,locator) VALUES(?,?,?,?)",
                (project, title.strip(), edition.strip(), locator.strip()))

    def references(self, project):
        return [dict(r) for r in self.db.execute(
            "SELECT id,title,edition,locator,created_at FROM reference_records WHERE project_id=? ORDER BY id",
            (project,))]

    def record_calculation(self, project, code, version, inputs, reference_id=None):
        snapshot = evaluate(code, version, inputs)
        if reference_id is not None:
            reference = self.db.execute(
                "SELECT id,title,edition,locator FROM reference_records WHERE project_id=? AND id=?",
                (project, reference_id)).fetchone()
            if reference is None:
                raise ValueError("Reference does not belong to this project")
            snapshot["user_reference"] = dict(reference)
            snapshot["reference_status"] = "user_selected_unverified"
        with self.db:
            cid = self._insert(
                "INSERT INTO calculation_records(project_id,reference_id,rule_code,rule_version,snapshot) VALUES(?,?,?,?,?)",
                (project, reference_id, code, version, json.dumps(snapshot, ensure_ascii=False)))
            self._audit(project, "calculation", cid, "create", {"code": code, "version": version})
        return {"id": cid, "snapshot": snapshot}

    def calculations(self, project):
        return [dict(id=r["id"], created_at=r["created_at"], snapshot=json.loads(r["snapshot"]))
                for r in self.db.execute(
                    "SELECT id,created_at,snapshot FROM calculation_records WHERE project_id=? ORDER BY id",
                    (project,))]
