# SPDX-License-Identifier: GPL-3.0-only
import sqlite3
import tempfile
import unittest
from pathlib import Path
from decimal import Decimal

from calculation_registry import evaluate, line_total, list_rules
from workspace import Workspace


class RegistryTests(unittest.TestCase):
    def test_registered_rules(self):
        rules = list_rules()
        self.assertEqual(len(rules), 3)
        self.assertEqual(len({(r["code"], r["version"]) for r in rules}), len(rules))
        for rule in rules:
            self.assertEqual(rule["verification_status"], "not_verified_against_contract_or_standard")

    def test_line_rounding_and_trace(self):
        r = evaluate("OC-COST-001", "1.0.0", {"quantity": "3", "unit_price": "1.005"})
        self.assertEqual(r["trace"][0]["value"], "3.015")
        self.assertEqual(r["result"], "3.02")
        self.assertEqual(line_total("3", "1.005"), Decimal("3.02"))

    def test_volume(self):
        r = evaluate("OC-EARTH-001", "1.0.0", {"area_start":"20","area_end":"30","length":"40"})
        self.assertEqual(Decimal(r["result"]), Decimal("1000"))
        self.assertEqual(r["output_unit"], "m3")

    def test_markup_is_explicit(self):
        r = evaluate("OC-COST-002", "1.0.0", {"direct_cost":"100", "markup_pct":"12.5"})
        self.assertEqual(Decimal(r["result"]), Decimal("112.5"))
        self.assertIn("No statutory markup", r["limitations"])

    def test_bad_rule_and_inputs(self):
        for code, version, inputs in [
            ("unknown","1.0.0",{}), ("OC-COST-001","2.0.0",{}),
            ("OC-COST-001","1.0.0",{"quantity":"1"}),
            ("OC-COST-001","1.0.0",{"quantity":"-1","unit_price":"1"}),
            ("OC-COST-001","1.0.0",{"quantity":"NaN","unit_price":"1"}),
            ("OC-COST-001","1.0.0",{"quantity":"0e10000000","unit_price":"1"}),
            ("OC-COST-001","1.0.0",{"quantity":"1","unit_price":"1","extra":"1"}),
        ]:
            with self.subTest(code=code, inputs=inputs), self.assertRaises(ValueError):
                evaluate(code,version,inputs)

    def test_existing_schema_migration_and_persistence(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"demo.sqlite"
            with sqlite3.connect(path) as db:
                schema = Path(__file__).resolve().parents[1]/"schema.sql"
                db.executescript(schema.read_text(encoding="utf-8"))
                db.execute("INSERT INTO projects(name,currency) VALUES('Synthetic','TRY')")
            db.close()
            w = Workspace(path)
            try:
                self.assertEqual(w.db.execute("PRAGMA user_version").fetchone()[0],4)
                self.assertEqual(w.db.execute("SELECT name FROM projects").fetchone()[0],"Synthetic")
                ref = w.add_reference(1,"Example source","Demo edition","Example section")
                rec = w.record_calculation(1,"OC-COST-001","1.0.0",{"quantity":"2","unit_price":"3"},ref)
                self.assertEqual(rec["snapshot"]["reference_status"],"user_selected_unverified")
                self.assertEqual(rec["snapshot"]["result"],"6.00")
                second = w.create_project("Other")
                with self.assertRaises(ValueError):
                    w.record_calculation(second,"OC-COST-001","1.0.0",{"quantity":"2","unit_price":"3"},ref)
                self.assertEqual(w.calculations(second),[])
            finally:
                w.close()
            w = Workspace(path)
            try:
                self.assertEqual(w.references(1)[0]["title"],"Example source")
                self.assertEqual(w.calculations(1)[0]["snapshot"],rec["snapshot"])
            finally:
                w.close()


if __name__ == "__main__":
    unittest.main()
