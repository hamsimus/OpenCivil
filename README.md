# OpenCivil v0.2.1-alpha

[Türkçe başlangıç rehberi](README.tr.md)

Open-source, offline-first engineering and project-controls toolkit for road and infrastructure construction. **Development preview; not an approved engineering or payment system.**

## What is available

| Component | Current capability |
| --- | --- |
| Calculation core | Nominal reinforcement mass, rectangular concrete volume, compacted asphalt mass, tonne-kilometre haulage |
| Studio | Turkish local browser interface; projects, work items, immutable prices, editable estimate scenarios and comparisons |
| Resource analysis | Versioned resource rates, saved analyses, explicit markup and controlled proposed prices |
| Project registers | 39 independent project-scoped templates, editable rows, revision checks, audit events and search |
| Local tools | Coefficient paste with preview and undo/redo, comparison TSV, optional offline XLSX conversion, backup and restore |
| Desktop | Optional standalone calculators using the same core; does not access Studio workspaces |

## Try Studio with synthetic data

Python 3.12 is recommended. From the repository root:

```sh
python -m pip install -r requirements-api.txt
python demo_workspace.py ../opencivil-demo.sqlite
```

The generator creates a **new** database only, outside the repository; it never overwrites a file. The data are fabricated, not market rates or engineering recommendations.

On Windows PowerShell:

```powershell
$env:OPENCIVIL_DB = "../opencivil-demo.sqlite"
python api.py
```

On Linux/macOS:

```sh
OPENCIVIL_DB=../opencivil-demo.sqlite python api.py
```

Open http://127.0.0.1:8765/ on the same computer. Under Mukayeseli keşif, compare A — İlk keşif and B — Alternatif keşif. Expected totals are A: 30,000.00 TRY, B: 34,200.00 TRY and A−B: −4,200.00 TRY. Inspect the saved 22.00 TRY/m³ generic analysis and the independent route register. See [local tools](docs/local-tools.md) and [local API](docs/local-api.md).

### Command-line calculations

The core uses Python 3.10+ with no external packages:

```sh
python opencivil.py --help
python opencivil.py rebar 16 100
python opencivil.py concrete 10 4 0.25
python opencivil.py asphalt 1000 7 50 2.4
python opencivil.py haulage 100 15 2.5
```

| Command | Inputs in order | Example result |
| --- | --- | --- |
| rebar | diameter (mm), length (m) | 157.833615 kg |
| concrete | length, width, depth (m) | 10 m³ |
| asphalt | length (m), width (m), thickness (mm), compacted density (t/m³) | 840 t |
| haulage | mass (t), distance (km), rate (currency units/t·km) | 3750 currency units |

### Optional desktop calculators

```sh
python -m pip install -r requirements-desktop.txt
python desktop.py
```

This English-language PySide6 source preview supports the four CLI calculations, displays formulas and assumptions, and accepts a decimal point or comma. It is not a packaged installer. Studio is the primary project workspace.

## Engineering and data limitations

- Rebar uses nominal circular area and steel density (default 7850 kg/m³); laps, waste and tolerances are excluded unless included in the length.
- Concrete is gross rectangular volume. Asphalt uses supplied compacted density and thickness. Haulage is a generic mass-distance-rate estimate.
- Calculations are not certified against any contract or standard. Register rows are independent entries, not automatic calculations or estimate postings. Unexplained rebar mass residual is not verified scrap.
- Studio is single-user, loopback-only, and has no production authentication or encryption at rest. Use only synthetic data. Back up trusted disposable workspaces before schema upgrades; the current schema is v4 and older versions cannot open it.
- No private KGM material, project workbooks or commercial records are bundled or allowed in the repository.

See [engineering rules](ENGINEERING_RULES.md), [privacy policy](PRIVACY.md), [architecture](ARCHITECTURE.md), [roadmap](ROADMAP.md), [calculation registry](docs/calculation-registry.md), [pricing workflow](docs/pricing-workspace.md), and [changelog](CHANGELOG.md).

## Tests and contributing

```sh
python -m unittest discover -s tests -v
python -m unittest discover -s tests -p api_smoke.py -v
python -m pip install -r requirements-sheet.txt
python -m unittest discover -s tests -p sheet_smoke.py -v
python -m pip install "playwright>=1.50,<2"
python -m playwright install chromium
python -m unittest discover -s tests -p studio_browser.py -v
python -m unittest discover -s tests -p desktop_smoke.py -v
```

API tests need API dependencies; desktop tests need PySide6 and Qt runtime libraries. CI runs core tests across Python versions and Windows/Linux. Report reproducible issues using fabricated inputs and expected units/results. Submit original changes with regression tests. No confidential material in issues, PRs, logs or releases.

## License

GPL-3.0-only. See [LICENSE](LICENSE). Distributed without warranty.
