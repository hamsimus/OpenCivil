# Development roadmap

## Immediate milestone: integrated unit price workspace
1. Audit current main and open PRs; verify exact-head CI.
2. Add project-scoped resource catalog and immutable resource price versions; migration and isolation tests.
3. Add editable resource-analysis rows, explicit coefficient/unit/rate/source, configurable markup, calculation trace, saved analysis revisions.
4. Add controlled creation of a proposed work-item price version from a saved analysis; preserve prior estimate versions.
5. Extend same-origin Studio with searchable catalog and analysis grid, row add/remove/duplicate, validation, unsaved-edit protection; add browser tests using synthetic data.
6. Add bulk paste/import preview only after validation and transaction semantics are clear.

## Subsequent milestones
- Comparative estimates: robust scenario editing, differences and traceable exports.
- Revised unit prices: implement only after applicable source, edition, contract, thresholds and rounding are verified privately.
- Reinforcement: diameter/grade/period ledger, verified scrap separate from unexplained residual, stock movements and reconciliation; cutting optimization later.
- Earthworks and haulage: chainage, volume intervals, material balance and weighted distance.
- Progress payments, cost control, production and reporting: immutable issued outputs and versioned changes.
- Local Excel import/export, backup/restore and Windows packaging; synthetic end-to-end pilot before real data.

This is an ordered plan, not a promise of dates or released versions. Prefer a complete, testable vertical slice over broad unfinished modules.
