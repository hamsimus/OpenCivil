# Project workspace foundation

This is the first offline data layer, not yet a complete end-user platform.

## Design

- SQLite database per local workspace; foreign keys and schema version.
- Project-scoped work items with unique position codes and explicit units.
- Immutable price versions: contract, estimate, new, revised. A scenario references a specific version.
- Named estimates with editable quantities and pinned prices.
- Line-by-line estimate comparison, including absent positions; difference is A minus B.
- Audit events for item and estimate edits. Local audit events are not tamper-proof signatures.
- A mass reconciliation helper for reinforcement. Residual is not automatically certified scrap.
- Monetary inputs are stored as decimal text; line totals rounded half up to two places for the initial generic model. No automatic statutory price determination.

## Planned modules

1. Editable grid with row add/edit, paste, validation and project selection.
2. Excel import mapping, preview and error report. Preserve original files and distinguish blank from explicit zero.
3. New unit price analysis: resource inputs, coefficients, prices, sources, approved price and version history.
4. Comparative estimates with selectable scenarios, price snapshots, change report and export.
5. Rebar ledger per diameter/grade and period: receipts, installed mass, usable offcuts, verified scrap, stock and transfers. Cutting-pattern optimization is a separate planned feature.
6. Approval workflow and immutable issued reports. Contract-specific formulas require independent review.

## Confidentiality

No operational workbook, actual supplier data, invoice data, credentials or contract amounts belong in the public repository. Tests use synthetic values only. Local SQLite files and project documents must remain outside tracked source directories. Do not sync project databases to GitHub.

## Test

```sh
python -m unittest discover -s tests -v
```

The existing CLI remains available. The workspace has no graphical data entry, Excel import or statutory pricing engine yet. Calculation rules and rounding policies must be validated against the applicable contract before use.
