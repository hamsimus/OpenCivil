# Calculation registry and reference metadata

The registry assigns explicit, immutable rule identifiers and versions to deterministic arithmetic functions. The initial rules are generic, independently implemented mathematics, not verified implementations of a particular standard or contract.

| Rule | Version | Purpose |
| --- | --- | --- |
| OC-COST-001 | 1.0.0 | Quantity times unit price, line rounded half up to two decimals |
| OC-EARTH-001 | 1.0.0 | Single-interval average end area volume |
| OC-COST-002 | 1.0.0 | Direct unit cost plus an explicitly supplied markup |

Each response includes the rule identity, inputs and units, intermediate values, result, limitations and verification status. Financial calculations use Decimal. There is no automatic legal or technical compliance decision. The markup rule is not a full new-price analysis. The volume rule does not determine payable quantities. A reference selected by a user does not verify a rule.

## Local references and snapshots

Workspace schema v2 adds metadata-only reference records (title, edition, section/page locator) and stored calculation snapshots. Existing v1 workspaces are migrated on open. Back up workspaces before upgrading. All records remain in the user's local database. The database does not accept document attachments through this API. Snapshots retain the version, result, trace and selected reference metadata; they are not tamper-proof approvals.

API:
- GET /api/rules
- POST /api/rules/{code}/{version}/evaluate
- GET/POST /api/projects/{project}/references
- GET/POST /api/projects/{project}/calculations

## Publication and review policy

Public repository changes must contain only original source code, independently derived general mathematical implementations, synthetic fixtures and permissible generic documentation. Do not commit private project records, uploaded documents, proprietary standards text, extracted tables, screenshots, workbook contents, source file names or derived datasets. No external document indexing, AI upload or synchronization is part of this feature.

Before introducing a standards-specific or contract-specific rule, privately verify the applicable edition, effective date, clause, scope, parameters, units, rounding and exceptions with an authorized source. Independent engineering review and contract-specific acceptance are required before operational use. Keep previous rule versions intact and add a new version for changed behavior. Do not label an unverified rule as approved.

This preview exposes the registry via the API; a graphical standards library, editable resource analysis, certification workflows and document import are not implemented.
