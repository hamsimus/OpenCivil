-- SPDX-License-Identifier: GPL-3.0-only
-- Reference metadata only; do not store source document bytes or extracted text.
CREATE TABLE IF NOT EXISTS reference_records (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES projects(id),
    title TEXT NOT NULL CHECK(length(trim(title))>0),
    edition TEXT NOT NULL CHECK(length(trim(edition))>0),
    locator TEXT NOT NULL CHECK(length(trim(locator))>0),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(project_id,id)
);
CREATE TABLE IF NOT EXISTS calculation_records (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES projects(id),
    reference_id INTEGER,
    rule_code TEXT NOT NULL,
    rule_version TEXT NOT NULL,
    snapshot TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(project_id,reference_id) REFERENCES reference_records(project_id,id)
);
PRAGMA user_version = 2;
