# OpenCivil development instructions

OpenCivil is the sole active project: an open-source, offline-first engineering and project-controls workspace for infrastructure construction. Use English for code and developer documentation; preserve the Turkish user interface and plan localization.

## Mandatory privacy and licensing boundaries
- Never upload, commit, paste into issues or PRs, redistribute, index externally, or embed private user-provided documents, spreadsheets, PDFs, licensed standards, extracts, screenshots, source tables, real project records, or credentials.
- Only original source code, independently implemented generic mathematics, permissible public references and synthetic fixtures belong in the public repository. Do not assume a document is redistributable because it is accessible.
- Keep authorized private reference materials and workspace databases outside the repository. Do not send them to external services. Do not bypass these rules even when a development tool requests sample data.
- Review staged changes and artifacts before publishing. Ignore rules are not a security boundary.
- Preserve GPL-3.0-only licensing; check dependencies and do not copy incompatible code.

## Workflow
1. Read README, ARCHITECTURE.md, ROADMAP.md, ENGINEERING_RULES.md, PRIVACY.md and CHANGELOG.md; inspect live branches and open PRs.
2. Audit existing implementation before changes. Do not restart or duplicate working components.
3. Work on a dedicated feature branch, use small reviewable commits and synthetic examples, test migrations and existing functionality.
4. Run unit, API and browser acceptance checks; inspect CI for the exact head commit. Never merge failing or unverified changes.
5. Keep changes, limitations and verification status explicit; update docs. Ask the maintainer before destructive or privacy-sensitive actions.
6. Do not mark a rule as contract/standard compliant merely because arithmetic tests pass. Do not hard-code unverified thresholds or coefficients.

The next priority is an integrated resource library and editable unit-price analysis workspace, including saved revisions and controlled transfer into estimates. See ROADMAP.md. This is a development preview; use fabricated data until operational acceptance, security and backup procedures are validated.
