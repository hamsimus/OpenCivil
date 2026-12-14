# SPDX-License-Identifier: GPL-3.0-only
import sqlite3
import tempfile
import unittest
from pathlib import Path
from contextlib import closing
from decimal import Decimal

from pricing import Pricing
from workspace import Workspace


class PricingTests(unittest.TestCase):
    def setUp(self):
        self.w = Workspace(":memory:")
        self.addCleanup(self.w.close)
        self.project = self.w.create_project("Synthetic")
        self.item = self.w.add_item(self.project, "P", "Demo", "m")
        self.service = Pricing(self.w, self.project)
        self.rate = self.service.add_rate("A", "Demo", "labor", "h", "Test", "1.005")
        self.rows = [{"rate_id": self.rate, "coefficient": "1"}]

    def test_versions_and_atomic_proposal(self):
        first = self.service.save(self.item, self.rows, "0")
        self.service.add_rate("A", "Demo", "labor", "h", "Test", "7")
        self.assertEqual([r["version"] for r in self.service.rates()], [2, 1])
        self.service.save(self.item, self.rows, "10")
        revisions = self.service.revisions(self.item)
        self.assertEqual([r["revision"] for r in revisions], [2, 1])
        self.assertEqual(revisions[1]["snapshot"], first["snapshot"])
        self.assertEqual(first["snapshot"]["proposed_unit_price"], "1.01")
        price = self.service.propose(first["id"])
        with self.assertRaises(sqlite3.IntegrityError):
            self.service.propose(first["id"])
        self.assertEqual(self.w.db.execute("SELECT count(*) FROM price_versions").fetchone()[0], 1)
        self.assertEqual(self.service.revisions(self.item)[1]["price_id"], price)

    def test_invalid_and_foreign(self):
        other = self.w.create_project("Other")
        foreign = Pricing(self.w, other)
        item = self.w.add_item(other, "P", "", "m")
        saved = self.service.save(self.item, self.rows, "0")
        for fn, args in [
            (foreign.save, (item, self.rows, "0")),
            (self.service.save, (item, self.rows, "0")),
            (foreign.propose, (saved["id"],)),
            (self.service.save, (self.item, self.rows, "-1")),
            (self.service.add_rate, ("A", "", "labor", "kg", "Test", "2")),
            (self.service.add_rate, ("B", "", "labor", "h", "Test", "NaN")),
        ]:
            with self.assertRaises(ValueError):
                fn(*args)
        self.assertEqual(foreign.rates(), [])
        self.assertEqual(len(self.service.revisions(self.item)), 1)

    def test_large_comparison_and_zero(self):
        w, p, i = self.w, self.project, self.item
        a, b = w.create_estimate(p, "A"), w.create_estimate(p, "B")
        price = w.add_price(p, i, "contract", "1e15", "Test")
        w.set_quantity(p, a, i, price, "1e15")
        w.set_quantity(p, b, i, price, "0")
        self.service.propose(self.service.save(i, self.rows, "0")["id"])
        self.assertEqual(w.compare(p, a, b)[0]["b"]["quantity"], "0")
        tiny = w.add_price(p, i, "contract", "0.01", "Test")
        w.set_quantity(p, b, i, tiny, "1")
        row = w.compare(p, a, b)[0]
        self.assertEqual(row["a"]["price_id"], price)
        self.assertEqual(row["quantity_a_minus_b"], Decimal("999999999999999"))
        self.assertEqual(row["difference_a_minus_b"], Decimal("9"*30+".99"))

    def test_upgrade_v2(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "demo.db"
            with closing(sqlite3.connect(path)) as db, db:
                for file in ["schema.sql", "migrations/002_calculations.sql"]:
                    db.executescript((root / file).read_text(encoding="utf8"))
                db.execute("INSERT INTO projects(name,currency) VALUES('Demo','TRY')")
            with closing(Workspace(path)) as w:
                self.assertEqual(w.db.execute("SELECT name FROM projects").fetchone()[0], "Demo")
                self.assertEqual(Pricing(w, 1).rates(), [])
                self.assertEqual(w.db.execute("PRAGMA foreign_key_check").fetchall(), [])
