# SPDX-License-Identifier: GPL-3.0-only
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from registers import TEMPLATES, listing, save
from workspace import Workspace


class Registers(unittest.TestCase):
    def setUp(self):
        self.w = Workspace(":memory:")
        self.addCleanup(self.w.close)
        self.p = self.w.create_project("Demo")

    def test_all_templates(self):
        for key, template in TEMPLATES.items():
            with self.subTest(key=key):
                fields = template["columns"]
                values = ["0" if f["numeric"] else "Sample" for f in fields]
                save(self.w, self.p, key, values)
                self.assertEqual(listing(self.w, self.p, key)["rows"][0]["values"], values)

    def test_version_and_isolation(self):
        other = self.w.create_project("Other")
        values = ["Demo", "0+000", "", "", "", "12,34", "0"]
        key = save(self.w, self.p, "volumes", values)["id"]
        self.assertEqual(listing(self.w, other, "volumes")["rows"], [])
        save(self.w, self.p, "volumes", values, key, 1)
        for project, version in [(other, 2), (self.p, 1)]:
            with self.assertRaises(ValueError):
                save(self.w, project, "volumes", values, key, version)
        for invalid in [[], [""]*7, values[:-1]+["-2"], values[:-1]+["NaN"]]:
            with self.assertRaises(ValueError):
                save(self.w, self.p, "volumes", invalid)
        result = listing(self.w, self.p, "volumes")
        self.assertEqual(result["totals"], {"Yarma m³": "12.34", "Dolgu m³": "0"})
        self.assertEqual(result["rows"][0]["revision"], 2)

    def test_v3_upgrade(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"test.sqlite"
            with closing(sqlite3.connect(path)) as db, db:
                for script in ["schema.sql", "migrations/002_calculations.sql", "migrations/003_pricing.sql"]:
                    db.executescript((root/script).read_text(encoding="utf8"))
                db.execute("INSERT INTO projects(name,currency) VALUES('Sample','TRY')")
            with closing(Workspace(path)) as w:
                save(w, 1, "profile", ["Demo", "", "", "", ""])
                self.assertEqual(w.db.execute("PRAGMA foreign_key_check").fetchall(), [])
