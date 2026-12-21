# OpenCivil

OpenCivil is an early-stage open-source civil and infrastructure engineering toolkit for transparent quantity and haulage estimates.

## Current development preview (v0.1.0)

- Nominal reinforcement mass (kg)
- Gross rectangular concrete volume (m³)
- Compacted asphalt mass (t)
- Simple tonne-kilometre haulage cost

All calculations use explicit SI units. Python 3.10+ is required; no third-party packages are needed for this preview.

## Quick start

Clone or download this repository and run these commands from its root:

```sh
python opencivil.py --help
python opencivil.py rebar 16 100
python opencivil.py concrete 10 4 0.25
python opencivil.py asphalt 1000 7 50 2.4
python opencivil.py haulage 100 15 2.5
python -m unittest discover -s tests -v
```

| Command | Inputs, in order | Example result |
|---|---|---|
| rebar | diameter (mm), total length (m) | 157.833615 kg |
| concrete | length, width, depth (m) | 10 m³ |
| asphalt | length (m), width (m), thickness (mm), compacted density (t/m³) | 840 t |
| haulage | mass (t), distance (km), rate (currency units/t·km) | 3750 currency units |

## Calculation assumptions

- Rebar: circular nominal cross-sectional area × total length × steel density (default 7850 kg/m³). Laps, waste, bends and manufacturing tolerances are not included unless reflected in the supplied length.
- Concrete: length × width × depth. Does not deduct openings or other voids.
- Asphalt: plan area × compacted thickness × project-specific compacted density. No loss or compaction allowance is added.
- Haulage: mass × distance × rate. Excludes taxes, fixed charges, return trips and contract-specific adjustments unless accounted for separately.

These are quantity estimates, not structural design or contract-certified payment calculations. Verify assumptions and inputs against applicable project specifications before professional use.

## Roadmap

Earthworks, a graphical desktop interface, spreadsheet exports and multilingual documentation are planned; they are not implemented in this preview.

## Contributing

Report reproducible calculation errors or suggest improvements through GitHub Issues. Include units, input values, expected output and the calculation method. Submit changes through pull requests and include tests. Do not upload confidential project data.

## License

GPL-3.0-only. See [LICENSE](LICENSE). Provided without warranty.

## Project workspace (developer preview)

See [workspace architecture](docs/project-workspace.md) for the offline SQLite data layer, versioned prices, comparative estimates and reinforcement reconciliation. The local Studio preview provides editable project data screens.

### Run Studio locally (development preview)

```sh
python -m pip install -r requirements-api.txt
python api.py
```

Open `http://127.0.0.1:8765/`. See [local API and Studio documentation](docs/local-api.md). Use fabricated data only; this is not a production-ready commercial workspace.

## Calculation registry (developer preview)

See [calculation registry and publication policy](docs/calculation-registry.md) for versioned arithmetic rules, local reference metadata and calculation snapshots. No technical standards or project workbooks are bundled. The rules are not verified against a contract or standard.

## Resource pricing and comparison (development preview)

See the [schema v3 workflow and audit](docs/pricing-workspace.md) before opening an existing workspace. Use a disposable copy with synthetic data. Opening the database upgrades it automatically.

See [local tools](docs/local-tools.md) for draft editing, private spreadsheet conversion and schema v3 and v4 recovery.

## Project registers (schema v4)

Back up a trusted synthetic workspace outside the repository before opening it. Schema v4 adds project registers and cannot be opened by older releases. Restore the previous backup to a new path to roll back.

In Studio, select a project and **06 · Proje altlıkları**, then choose a group and register. The 39 independent templates cover planning, costs, site operations, alignment, structures and groundworks. Each row needs its first field. Decimal fields are nonnegative. Save each row individually. Search scans all current rows and pages show 50 matches at a time. Selected additive columns show unfiltered sums across all entries. Avoid duplicate periods and overlapping revisions. No engineering formulas, payment certification or automatic posting to estimates are performed.

GET /api/registers describes fields. GET and POST /api/projects/{project}/registers/{key} read and save ordered string arrays in the values field. To edit, include entry ID and current revision. Stale edits fail without overwriting a newer row. Audit events store each saved version locally. Preserve existing template keys and column positions across upgrades or provide a data migration. No document upload or workbook synchronization is involved.
