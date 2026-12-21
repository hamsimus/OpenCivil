# Local API developer preview

The HTTP layer connects editable workspaces to a same-origin user interface. It is single-user and intended only for a trusted local computer; there is no authentication, role management or encryption at rest. Do not expose it to a LAN or the internet. Do not run it with real commercial records until security, backup, validation and acceptance checks are complete.

## Run locally

```sh
python -m pip install -r requirements-api.txt
python api.py
```

Open http://127.0.0.1:8765/ for Studio, or http://127.0.0.1:8765/openapi.json for the local API schema. Interactive documentation is disabled to avoid third-party scripts. The server binds to loopback. Its default database is in the user's home directory, outside the source tree. OPENCIVIL_DB can specify another local path. Keep databases and backups private. The API does not integrate with OpenAI services or send project records to external services.

## Capabilities

- Create and list projects.
- Add and list work items; edit descriptions.
- Add and list immutable price versions.
- Create and list estimates; add or update estimate lines.
- Read estimate rows and compare two estimates.
- Calculate reinforcement mass reconciliation (not a verified scrap ledger).
- Versioned calculation records and reference metadata; resource rate versions, analysis revisions and proposed prices.
- Schema v4 independent project registers with row revisions and audit events.

Prices and quantities must be JSON decimal strings. Computed decimal outputs are strings, preserving precision without binary floating-point conversion.

## Tests

```sh
python -m unittest discover -s tests -p api_smoke.py -v
```

Tests use temporary SQLite files and fabricated example values. The API has no spreadsheet importer, user accounts or approval workflow yet.

## Studio grid preview

The Turkish-language Studio UI is served by the local API. The first version uses dependency-free browser JavaScript, HTML and CSS so that no frontend build tool or external CDN is needed. It supports project creation, a searchable position catalog, editable descriptions, immutable price versions, scenario creation, per-row quantity and price selection, saved totals, two-scenario comparison and a non-persistent reinforcement mass-balance calculator.

Changes are saved explicitly per row; unsaved edits are marked and a warning is shown before discarding them. Blank quantities are not saved as zero. Prices and quantities are sent as decimal strings; the browser sums the server-rounded line totals using integer cents. Coefficient batch preview, draft undo/redo, resource-based analyses, comparison TSV exports and independent project registers are implemented. Optional spreadsheet conversion runs outside the API. Direct workbook import, row deletion, cutting optimization and formal estimate approvals are not implemented. Use only synthetic data during this development preview.

Browser acceptance test (development only):

```sh
python -m pip install "playwright>=1.50,<2"
python -m playwright install chromium
python -m unittest discover -s tests -p studio_browser.py -v
```

## Schema v4 project registers

GET /api/registers describes the templates. GET and POST /api/projects/{project}/registers/{key} read and save ordered string arrays in the values field. To edit, include entry ID and current revision. Stale edits fail without overwriting a newer row. Audit events store each saved version locally. Preserve existing template keys and column positions across upgrades or supply a migration.

Open Studio and select Proje altlıkları. Choose a group and register. The 39 independent templates cover planning, costs, site operations, alignment, structures and groundworks. Each row requires its first field; numeric fields are nonnegative. Save each row individually. Search scans all current rows and shows 50 matches per page. Selected additive columns show unfiltered sums across all rows; avoid duplicate periods or overlapping revisions. Entries do not post to estimates or perform engineering calculations. No document upload or workbook synchronization is involved.

Back up a trusted synthetic workspace outside the source tree before opening it. Schema v4 cannot be opened by older releases; restore the old backup to a new path to roll back.
