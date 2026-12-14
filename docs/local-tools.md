# Offline data tools

Use synthetic data only. Keep inputs, results and backups outside the checkout, shared folders and cloud sync. These commands perform local file operations. No document upload endpoint is provided.

## Studio

Select first and last resource row numbers. Paste one coefficient per line or one value for the entire selection. Check the preview before applying. Invalid selections, negative values, excess precision and multi-column data are rejected. Only saving a revision persists the draft. Undo and redo cover the last 50 draft changes including individual input events. Loading a revision resets history. Confirmation before proposing a price is a local review prompt, not a signed approval or authorization system.

Download the current comparison as UTF-8 TSV. It includes project, currency, scenario and price IDs with A minus B deltas. Empty cells preserve missing sides. Text fields have an apostrophe prefix for spreadsheet safety. Keep this file private. Re-run comparison to reflect external edits.

## Optional local conversions

Install with `python -m pip install -r requirements-sheet.txt`. Use trusted, small, synthetic files only. The reader opens the workbook locally, outputs only the requested single column (up to 500 literal coefficients) and rejects formulas in that selection. Expanded archive limit is 20 MB. Copy the resulting text into the preview. Excel numeric cells may already have lost precision. The comparison writer stores all fields as literal text to preserve identifiers and decimals.

```sh
python local_sheet.py ../sample.xlsx ../values.txt --sheet Demo --cells B2:B5
python local_sheet.py ../comparison.tsv ../comparison.xlsx
python -m unittest discover -s tests -p sheet_smoke.py
```

## Workspace recovery

Stop Studio first. Use a private directory with restricted permissions. Backups contain the complete unencrypted database. Use only trusted schema v3 or v4 sources. Both commands use the SQLite backup API and verify integrity and foreign keys. Neither overwrites a destination. Check the restored project in a separate session before switching workspaces.

```sh
python local_backup.py backup ../demo.sqlite ../copy.sqlite
python local_backup.py restore ../copy.sqlite ../restored.sqlite
OPENCIVIL_DB=../restored.sqlite python api.py
```
