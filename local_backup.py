# SPDX-License-Identifier: GPL-3.0-only
"""Offline SQLite backup and restore to a new path only."""
import argparse
import sqlite3
from contextlib import closing
from pathlib import Path


def copy_workspace(source, target):
    source, target = Path(source).resolve(strict=True), Path(target).absolute()
    if target.resolve().is_relative_to(Path(__file__).resolve().parent):
        raise ValueError("Choose a destination outside the source tree")
    with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as db:
        if db.execute("PRAGMA user_version").fetchone()[0] not in (3, 4):
            raise ValueError("Expected schema v3 or v4")
        db.execute("SELECT snapshot FROM analyses LIMIT 0")
        db.execute("SELECT currency FROM projects LIMIT 0")
        target.touch(mode=0o600, exist_ok=False)
        try:
            with closing(sqlite3.connect(target)) as dest:
                db.backup(dest)
                if dest.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                    raise ValueError("Integrity check failed")
                if dest.execute("PRAGMA foreign_key_check").fetchone():
                    raise ValueError("Broken foreign keys")
        except Exception:
            target.unlink()
            raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("backup", "restore"))
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    copy_workspace(args.source, args.destination)
