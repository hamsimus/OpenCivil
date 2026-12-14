# Resource pricing workspace and engineering audit

## Studio workflow

1. Create a synthetic project and a work item. In **Rayiç ve analiz**, select the output item. Create a resource with a code, category, unit, source label and rate in the project currency. Reusing a code creates the next version with the same unit and category.
2. Search and add the desired version. Enter consumption per output unit and an explicit percentage (including zero). Use Tab between controls and Enter, Shift+Enter or vertical arrows between input rows. Duplicate or remove rows before saving. Editing invalidates displayed amounts. Changing revision or leaving with pending table edits triggers a warning.
3. **Hesapla ve revizyon kaydet** saves a new revision every time. Inspect the trace. For a synthetic example, 2 kg/m at 2.50 TRY/kg plus 10% yields 5.50 TRY/m. OC-YBF-001 rounds the final price half up to cents. No contractual approval, unit conversion or automatic dimensional verification is implied.
4. **Öneri fiyatı oluştur** makes one new price per saved revision. Select its version and save a quantity explicitly in the estimate editor. Previous estimates retain their price references. Compare two saved scenarios. Differences use A minus B. Missing entries contribute zero to deltas but display a dash. Each scenario total sums rounded line amounts.

## Storage and API

With the service stopped, back up the database outside the repository before upgrading. Startup applies pending scripts in one SQLite transaction. Older code cannot open schema v3. Restore the backup with the old version to roll back. Never publish databases, private reference material, credentials or real project examples.

Relative to `/api/projects/{project}`:

- GET/POST `/rates` lists versions or accepts code, category, description, unit, source and rate.
- GET/POST `/items/{item}/analyses` lists snapshots or takes rows of rate_id and coefficient plus markup_pct. Monetary and decimal inputs are strings. The server resolves version IDs within the project and invokes the existing engine. Snapshots retain the output unit, currency, rate IDs, sources, quantities, intermediate values and verification status.
- POST `/analyses/{analysis}/proposal` takes no price input. A unique mapping and the price and audit inserts commit together. A duplicate returns 409. A proposed value above the existing price input limit (10^15) cannot be transferred.

## Review of main fc0d9b9

History reviewed through merged PRs 1, 3–7. PR 2 at 3adf3f3 was conflicting despite successful checks. Keep Studio authoritative until desktop packaging is reconciled. PR 8 at 7ebc98a was mergeable with successful checks. Its six handoff documents informed this work. No run was returned for the exact main SHA at review time.

- **Financial correctness.** The CLI uses floats for physical estimates. Keep financial posting on the Decimal path. Comparison subtraction formerly used 28 significant digits, losing cents at the accepted upper bounds. This branch uses 40 and tests a 10^30 total less one cent. Generic arithmetic tests do not certify a payment, design or standard.
- **Persistence.** Project foreign keys and versioned estimate prices were already present. The stateless analysis endpoint lacked provenance after closing the browser. A separate pricing service now serializes revision allocation and saves reproducible snapshots. Append-only behavior is enforced by service operations, not against a user editing SQLite directly. Existing item and estimate updates lack optimistic concurrency checks. Keep one editor active.
- **Access and privacy.** Preserve loopback binding, host/origin checks, CSP and text-only rendering. There is no authentication, encrypted storage or tested operational restore process. Do not expose the API to a network or enter commercial records. Review local permissions and backup recovery before a pilot.
- **Scale and usability.** Estimate loading still requests prices per item and revision lists include full traces. Benchmark large synthetic catalogs before pagination, batching and grid virtualization. Bulk paste, spreadsheet interchange, signed exports, formal approval and accessibility review remain open.
- **Verification.** The existing Actions workflow discovers the new unit tests and runs the expanded API and Chromium suites. Run the three commands below from the repository with API requirements and Playwright Chromium installed. CHROMIUM_PATH optionally selects a local browser. Dependency ranges are not locked. The local Starlette TestClient reported an httpx deprecation warning. Validate compatible versions before pinning.

```sh
python -m unittest discover -s tests
python -m unittest discover -s tests -p api_smoke.py
python -m unittest discover -s tests -p studio_browser.py
```
