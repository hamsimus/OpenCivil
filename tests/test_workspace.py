# SPDX-License-Identifier: GPL-3.0-only
import sqlite3
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from workspace import Workspace, line_total, rebar_balance


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name)/"test.sqlite"
        self.w = Workspace(self.path)
        self.p = self.w.create_project("Synthetic road")
        self.i = self.w.add_item(self.p,"DEMO-01","Sample excavation","m3")
        self.price = self.w.add_price(self.p,self.i,"contract","12.345678","Synthetic")
        self.a = self.w.create_estimate(self.p,"Baseline")
        self.b = self.w.create_estimate(self.p,"Alternative")

    def tearDown(self):
        self.w.close()
        self.tmp.cleanup()

    def test_persistence_and_edit(self):
        self.w.set_quantity(self.p,self.a,self.i,self.price,"10")
        self.w.set_quantity(self.p,self.a,self.i,self.price,"20")
        self.w.close()
        self.w = Workspace(self.path)
        self.assertEqual(self.w.estimate_rows(self.p,self.a)[0]["total"],Decimal("246.91"))
        self.assertEqual(self.w.db.execute("SELECT count(*) FROM audit_events WHERE action='set_line'").fetchone()[0],2)

    def test_comparison_with_missing_line(self):
        self.w.set_quantity(self.p,self.a,self.i,self.price,"10")
        row = self.w.compare(self.p,self.a,self.b)[0]
        self.assertIsNone(row["b"])
        self.assertEqual(row["difference_a_minus_b"],Decimal("123.46"))

    def test_price_versions_preserve_baseline(self):
        self.w.set_quantity(self.p,self.a,self.i,self.price,"10")
        new = self.w.add_price(self.p,self.i,"contract","15","Synthetic change")
        self.w.set_quantity(self.p,self.b,self.i,new,"10")
        row = self.w.compare(self.p,self.a,self.b)[0]
        self.assertEqual(row["difference_a_minus_b"],Decimal("-26.54"))
        self.assertEqual(self.w.db.execute("SELECT version FROM price_versions WHERE id=?",(new,)).fetchone()[0],2)

    def test_cross_project_reference_rejected(self):
        other = self.w.create_project("Other")
        foreign_est = self.w.create_estimate(other,"Other")
        with self.assertRaises(sqlite3.IntegrityError):
            self.w.set_quantity(self.p,foreign_est,self.i,self.price,"10")

    def test_edit_description(self):
        self.w.update_item(self.p,self.i,"Changed")
        self.w.set_quantity(self.p,self.a,self.i,self.price,"1")
        self.assertEqual(self.w.estimate_rows(self.p,self.a)[0]["description"],"Changed")

    def test_rounding(self):
        self.assertEqual(line_total("1","1.005"),Decimal("1.01"))

    def test_bad_quantity(self):
        for value in ("-1","NaN","Infinity","0.0000000001"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.w.set_quantity(self.p,self.a,self.i,self.price,value)

    def test_rebar_balance(self):
        r = rebar_balance(100,1000,900,100,20,30)
        self.assertEqual(r["residual_kg"],50)
        self.assertEqual(r["consumed_kg"],950)

    def test_negative_residual_flagged(self):
        self.assertTrue(rebar_balance(0,100,120,0)["needs_reconciliation"])

    def test_zero_denominator(self):
        self.assertIsNone(rebar_balance(0,0,0,0)["residual_pct"])


if __name__ == "__main__":
    unittest.main()
