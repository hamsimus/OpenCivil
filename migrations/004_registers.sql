-- SPDX-License-Identifier: GPL-3.0-only
CREATE TABLE register_entries (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES projects(id),
    template TEXT NOT NULL,
    revision INTEGER NOT NULL DEFAULT 1 CHECK(revision > 0),
    payload TEXT NOT NULL,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX register_lookup ON register_entries(project_id, template, id);
PRAGMA user_version = 4;
