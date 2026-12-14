# SPDX-License-Identifier: GPL-3.0-only
"""Project pricing transactions. Only the domain engine computes costs."""
import json

from calculation_registry import decimal_text
from unit_price_analysis import CATEGORIES, analyze_unit_price


class Pricing:
    def __init__(self, workspace, project):
        self.w = workspace
        self.db = workspace.db
        self.project = project

    def rates(self):
        return [dict(r) for r in self.db.execute(
            "SELECT * FROM resource_rates WHERE project_id=? ORDER BY code,version DESC",
            (self.project,))]

    def add_rate(self, code, description, category, unit, source, rate):
        code, unit, source = code.strip(), unit.strip(), source.strip()
        if not code or not unit or not source or category not in CATEGORIES:
            raise ValueError("Invalid resource metadata")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            old = self.db.execute("""
                SELECT unit,category,version FROM resource_rates
                WHERE project_id=? AND code=? ORDER BY version DESC LIMIT 1
            """, (self.project, code)).fetchone()
            if old and (old["unit"] != unit or old["category"] != category):
                raise ValueError("Resource unit and category must match earlier versions")
            version = old["version"] + 1 if old else 1
            key = self.w._insert("""
                INSERT INTO resource_rates(project_id,code,description,category,unit,source,rate,version)
                VALUES(?,?,?,?,?,?,?,?)
            """, (self.project, code, description, category, unit, source, decimal_text(rate), version))
            self.w._audit(self.project, "rate", key, "create", {"code": code, "version": version})
            return key

    def revisions(self, item):
        rows = self.db.execute("""
            SELECT a.id,a.revision,a.created_at,a.snapshot,p.price_id FROM analyses a
            LEFT JOIN proposals p ON a.id=p.analysis_id WHERE a.project_id=? AND a.item_id=?
            ORDER BY a.revision DESC
        """, (self.project, item))
        return [dict(r, snapshot=json.loads(r["snapshot"])) for r in rows]

    def save(self, item, rows, markup_pct):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            output = self.db.execute("""
                SELECT w.code,w.unit,p.currency FROM work_items w JOIN projects p ON w.project_id=p.id
                WHERE w.project_id=? AND w.id=?
            """, (self.project, item)).fetchone()
            if not output:
                raise ValueError("Unknown work item")
            inputs = []
            for line in rows:
                rate = self.db.execute("SELECT * FROM resource_rates WHERE project_id=? AND id=?",
                                       (self.project, line["rate_id"])).fetchone()
                if not rate:
                    raise ValueError("Unknown resource version")
                inputs.append(dict(rate, coefficient=line["coefficient"]))
            snapshot = analyze_unit_price(inputs, markup_pct)
            snapshot["output"] = dict(output)
            for line, resource in zip(snapshot["lines"], inputs):
                line.update(rate_id=resource["id"], rate_version=resource["version"])
            revision = self.db.execute(
                "SELECT COALESCE(MAX(revision),0)+1 FROM analyses WHERE item_id=?", (item,)).fetchone()[0]
            key = self.w._insert("""
                INSERT INTO analyses(project_id,item_id,revision,snapshot) VALUES(?,?,?,?)
            """, (self.project, item, revision, json.dumps(snapshot, ensure_ascii=False)))
            self.w._audit(self.project, "analysis", key, "create", {"item": item, "revision": revision})
            return {"id": key, "revision": revision, "snapshot": snapshot}

    def propose(self, analysis):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self.db.execute("SELECT * FROM analyses WHERE project_id=? AND id=?",
                                  (self.project, analysis)).fetchone()
            if not row:
                raise ValueError("Unknown analysis")
            value = decimal_text(json.loads(row["snapshot"])["proposed_unit_price"])
            price = self.w._insert_price(self.project, row["item_id"], "new", value,
                                         f'Analiz #{analysis} · R{row["revision"]} · Öneri')
            self.db.execute("INSERT INTO proposals(analysis_id,price_id,project_id,item_id) VALUES(?,?,?,?)",
                            (analysis, price, self.project, row["item_id"]))
            self.w._audit(self.project, "analysis", analysis, "propose", {"price": price})
            return price
