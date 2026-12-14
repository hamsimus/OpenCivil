-- SPDX-License-Identifier: GPL-3.0-only
CREATE TABLE resource_rates (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES projects(id),
    code TEXT NOT NULL, description TEXT NOT NULL, category TEXT NOT NULL,
    unit TEXT NOT NULL, rate TEXT NOT NULL, source TEXT NOT NULL,
    version INTEGER NOT NULL CHECK(version > 0),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(project_id,code,version)
);
CREATE TABLE analyses (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL, item_id INTEGER NOT NULL,
    revision INTEGER NOT NULL CHECK(revision > 0), snapshot TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(project_id,item_id) REFERENCES work_items(project_id,id),
    UNIQUE(item_id,revision), UNIQUE(project_id,item_id,id)
);
CREATE TABLE proposals (
    analysis_id INTEGER PRIMARY KEY, price_id INTEGER NOT NULL UNIQUE,
    project_id INTEGER NOT NULL, item_id INTEGER NOT NULL,
    FOREIGN KEY(project_id,item_id,analysis_id) REFERENCES analyses(project_id,item_id,id),
    FOREIGN KEY(project_id,item_id,price_id) REFERENCES price_versions(project_id,item_id,id)
);
PRAGMA user_version = 3;
