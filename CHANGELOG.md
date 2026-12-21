# Development changelog

## v0.2.1-alpha candidate

- Load estimate price choices in one project-scoped request and hide stale project controls while switching.
- Show Turkish estimate totals and a responsive comparison summary. Keep exported decimals machine-readable.
- Disable CDN-backed documentation views on the local API. The schema remains available at /openapi.json.
- Retain schema v4 and the development-only scope. No new engineering rules.

## v0.2.0-alpha

- #1: core quantity and haulage calculators and cross-platform tests.
- #3–#4: SQLite project workspace, versioned prices, estimates and local FastAPI service.
- #5–#6: editable Turkish Studio, browser tests, versioned calculation registry and reference metadata.
- #7–#9: generic resource-based analysis, persisted revisions, proposed prices and estimate comparisons; development documentation.
- #10: coefficient preview, draft undo/redo, explicit proposal confirmation, TSV comparison exports, optional local spreadsheet conversion and backup/restore.
- #11: schema v4 project registers, optimistic revision checks, independent audit events, search, pagination and selected totals.
- #2 introduced the standalone four-calculator PySide6 interface and desktop smoke tests.
- Added an opt-in synthetic road-project generator and regression tests for scenario totals and no-overwrite behavior.

This is a development preview, not a stable release. Schema migrations are forward-only; take a backup before opening an existing workspace. No professional certification or production security is implied.
