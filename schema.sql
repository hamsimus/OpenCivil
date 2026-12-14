-- SPDX-License-Identifier: GPL-3.0-only
-- Initial offline workspace schema. Decimals are stored as canonical text.
CREATE TABLE projects (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL CHECK(length(trim(name)) > 0),
    currency TEXT NOT NULL CHECK(length(currency)=3),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE work_items (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES projects(id),
    code TEXT NOT NULL CHECK(length(trim(code)) > 0),
    description TEXT NOT NULL,
    unit TEXT NOT NULL CHECK(length(trim(unit)) > 0),
    UNIQUE(project_id, code), UNIQUE(project_id,id)
);
CREATE TABLE price_versions (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN ('contract','estimate','new','revised')),
    version INTEGER NOT NULL CHECK(version > 0),
    amount TEXT NOT NULL,
    source TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(project_id,item_id) REFERENCES work_items(project_id,id),
    UNIQUE(item_id,kind,version), UNIQUE(project_id,item_id,id)
);
CREATE TABLE estimates (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES projects(id),
    name TEXT NOT NULL CHECK(length(trim(name)) > 0),
    UNIQUE(project_id,name), UNIQUE(project_id,id)
);
CREATE TABLE estimate_lines (
    project_id INTEGER NOT NULL,
    estimate_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    price_id INTEGER NOT NULL,
    quantity TEXT NOT NULL,
    PRIMARY KEY(estimate_id,item_id),
    FOREIGN KEY(project_id,estimate_id) REFERENCES estimates(project_id,id),
    FOREIGN KEY(project_id,item_id,price_id) REFERENCES price_versions(project_id,item_id,id)
);
CREATE TABLE audit_events (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL REFERENCES projects(id),
    entity TEXT NOT NULL,
    entity_id INTEGER NOT NULL,
    action TEXT NOT NULL,
    details TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
PRAGMA user_version = 1;
