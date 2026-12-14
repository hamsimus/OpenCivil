# Engineering rules and verification

Each calculation has a stable identifier and version, explicit input and output units, assumptions, source classification, intermediate values, rounding policy and verification status. Record exact inputs and outputs for reproducibility. Use Decimal for monetary amounts and clearly distinguish calculation precision from display precision.

Generic arithmetic is not evidence of compliance. For standards- or contract-specific behavior, privately identify the applicable source edition, clause, scope, exceptions, project-specific precedence and effective date. If access, provenance or applicability is uncertain, leave the rule unverified. Do not invent source references or silently choose a coefficient.

Resource analysis: coefficient means resource quantity per output unit; rate means currency per resource unit; validate compatible units and currency. Markup is explicit, not a default statutory entitlement. Current generic analysis rounds the final proposed price half up to two places; contractual policy may differ. Separate proposed and approved prices.

Estimate comparison: preserve missing versus explicit zero, price version, scenario and sign convention. Reinforcement: distinguish unexplained mass residual from verified scrap. No automatic structural safety or contract-certified payment claims.

Tests must include ordinary examples, zero, negative and invalid inputs, boundary behavior, rounding, version preservation and migration. Independent engineering/contract review is required before operational use.
