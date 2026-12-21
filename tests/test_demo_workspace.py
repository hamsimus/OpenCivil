# SPDX-License-Identifier: GPL-3.0-only
from contextlib import closing
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest

from demo_workspace import create_demo
from pricing import Pricing
from registers import listing
from workspace import Workspace


class DemoWorkspaceTests(unittest.TestCase):
    def test_new_sample_and_comparison(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "demo.sqlite"
            project, a, b = create_demo(path)
            with closing(Workspace(path)) as w:
                rows = w.compare(project, a, b)
                self.assertEqual(sum(r["total_a"] for r in rows), Decimal("30000.00"))
                self.assertEqual(sum(r["total_b"] for r in rows), Decimal("34200.00"))
                self.assertEqual(sum(r["difference_a_minus_b"] for r in rows), Decimal("-4200.00"))
                self.assertEqual(len(Pricing(w, project).rates()), 2)
                self.assertEqual(len(listing(w, project, "route")["rows"]), 1)
                self.assertEqual(w.db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                self.assertEqual(w.db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_refuses_existing_file_and_repo_destination(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "existing.sqlite"
            path.write_bytes(b"untouched")
            with self.assertRaises(FileExistsError):
                create_demo(path)
            self.assertEqual(path.read_bytes(), b"untouched")
        with self.assertRaises(ValueError):
            create_demo(Path(__file__).parent / "blocked.sqlite")
