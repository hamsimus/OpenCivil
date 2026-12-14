# Architecture

## Current implemented foundation
- Python engineering calculation core, Decimal-based estimate amounts and versioned calculation registry.
- Local SQLite workspace (schema v2), project-scoped positions, price versions, estimate scenarios, audit records, calculation snapshots and reference metadata.
- Local-only FastAPI service bound to loopback; no production authentication, encryption at rest or multi-user authorization.
- Same-origin Turkish Studio UI in HTML/CSS/JavaScript: projects, editable position descriptions, price versions, scenario quantities, comparisons and temporary reinforcement mass balance.
- Generic resource-based unit price arithmetic and API, without persisted analyses or editable analysis UI.
- GitHub Actions unit, API and Chromium browser tests.

## Target boundaries
Domain calculation functions must be independent of presentation and persistence. Application services validate inputs and manage transactions; repositories maintain project isolation; API exposes explicit versioned operations; reusable editable grids present input cells separately from derived values. Financial values travel as decimal strings. Approved outputs need snapshots rather than live recomputation against mutable records.

Keep private reference metadata and operational data local. The public application contains no restricted source text or example workbooks. A future desktop distribution should package the tested local service and interface without exposing the service externally. Evaluate frontend frameworks or PostgreSQL only when justified by concrete requirements. The older desktop-preview branch is not the authoritative UI and needs reconciliation or a documented retirement decision.

## Outstanding quality requirements
Review transaction and migration safety, cross-project constraints, input validation, audit semantics, dependency reproducibility, local access controls, backup/restore, accessibility, locale handling and Windows packaging before a pilot. Do not claim production readiness.
