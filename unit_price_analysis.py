# SPDX-License-Identifier: GPL-3.0-only
"""Generic resource-based unit price analysis, not a contract pricing decision."""
from decimal import Decimal, ROUND_HALF_UP, localcontext
from calculation_registry import decimal_value

CATEGORIES = ("material", "labor", "equipment", "transport", "other")
VERSION = "1.0.0"


def _fmt(value):
    return format(value, "f")


def analyze_unit_price(rows, markup_pct):
    """Cost per one output unit. All rows use one currency and compatible units.

    Coefficient = resource units per output unit; rate = currency per resource unit.
    Markup is user supplied and applied to the unrounded sum, not each row.
    Only the final proposed price is rounded (half up, two decimal places).
    """
    if not isinstance(rows, list) or not 1 <= len(rows) <= 500:
        raise ValueError("Enter between 1 and 500 resource rows")
    with localcontext() as ctx:
        ctx.prec = 70
        markup_pct = decimal_value(markup_pct)
        totals = {category: Decimal(0) for category in CATEGORIES}
        trace = []
        for index, row in enumerate(rows, 1):
            category = row["category"]
            if category not in CATEGORIES:
                raise ValueError("Unknown resource category")
            code = row["code"].strip()
            unit = row["unit"].strip()
            source = row["source"].strip()
            if not code or not unit or not source:
                raise ValueError("Resource code, unit and price source are required")
            coefficient = decimal_value(row["coefficient"])
            rate = decimal_value(row["rate"])
            amount = coefficient * rate
            totals[category] += amount
            trace.append({"row": index, "category": category, "code": code,
                          "description": row.get("description", ""), "unit": unit,
                          "source": source, "coefficient": _fmt(coefficient),
                          "rate": _fmt(rate), "amount": _fmt(amount)})
        direct = sum(totals.values(), Decimal(0))
        markup = direct * markup_pct / 100
        raw = direct + markup
        return {
            "rule_code": "OC-YBF-001", "version": VERSION,
            "verification_status": "not_verified_against_contract_or_standard",
            "lines": trace, "category_totals": {k: _fmt(v) for k,v in totals.items()},
            "direct_cost": _fmt(direct), "markup_pct": _fmt(markup_pct),
            "markup_amount": _fmt(markup), "unrounded_price": _fmt(raw),
            "proposed_unit_price": _fmt(raw.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
            "rounding": "Final proposed unit price only: 2 decimal places, half up",
            "limitations": "One currency; no taxes, discounts, statutory coefficients or contractual approval. User must validate units, sources and applicable markup."
        }
