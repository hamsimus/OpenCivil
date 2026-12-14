# Local API developer preview

The HTTP layer connects editable workspaces to a future same-origin user interface. It is single-user and intended only for a trusted local computer; there is no authentication, role management or encryption at rest. Do not expose it to a LAN or the internet. Do not run it with real commercial records until security, backup, validation and acceptance checks are complete.

## Run locally

```sh
python -m pip install -r requirements-api.txt
python api.py
```

Open http://127.0.0.1:8765/docs for the generated API documentation. The server binds to loopback. Its default database is in the user's home directory, outside the source tree. OPENCIVIL_DB can specify another local path. Keep databases and backups private. The API does not integrate with OpenAI services or send project records to external services.

## Capabilities

- Create and list projects.
- Add and list work items; edit descriptions.
- Add and list immutable price versions.
- Create and list estimates; add or update estimate lines.
- Read estimate rows and compare two estimates.
- Calculate reinforcement mass reconciliation (not a verified scrap ledger).

Prices and quantities must be JSON decimal strings. Computed decimal outputs are strings, preserving precision without binary floating-point conversion.

## Tests

```sh
python -m unittest discover -s tests -p api_smoke.py -v
```

Tests use temporary SQLite files and fabricated example values. The API has no spreadsheet importer, editable graphical grid, user accounts or approval workflow yet.
