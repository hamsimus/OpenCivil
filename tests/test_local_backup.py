# SPDX-License-Identifier: GPL-3.0-only
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from local_backup import copy_workspace
from workspace import Workspace


class BackupTests(unittest.TestCase):
    def test_roundtrip_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, backup, restored = [Path(tmp)/name for name in ("demo", "copy", "restored")]
            with closing(Workspace(source)) as w:
                w.create_project("Demo")
            copy_workspace(source, backup)
            copy_workspace(backup, restored)
            with self.assertRaises(FileExistsError):
                copy_workspace(backup, source)
            with closing(Workspace(restored)) as w:
                self.assertEqual(w.db.execute("SELECT name FROM projects").fetchone()[0], "Demo")
            with self.assertRaises(ValueError):
                copy_workspace(source, Path(__file__).parent/"blocked.sqlite")
            empty = Path(tmp)/"empty"
            empty.touch()
            with self.assertRaises(ValueError):
                copy_workspace(empty, Path(tmp)/"invalid")
