# SPDX-License-Identifier: GPL-3.0-only
"""Versioned, deterministic arithmetic rules. No external standards are bundled."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, localcontext
from types import MappingProxyType


def decimal_value(value):
    if isinstance(value, bool):
        raise ValueError("Expected a non-negative decimal")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError("Invalid decimal") from None
    if not result.is_finite() or result < 0 or result > Decimal("1e15"):
        raise ValueError("Decimal outside supported range")
    if not -9 <= result.as_tuple().exponent <= 15:
        raise ValueError("Unsupported decimal scale (at most nine decimal places)")
    return result


def decimal_text(value):
    return format(decimal_value(value), "f")


@dataclass(frozen=True)
class Rule:
    code: str
    version: str
    title: str
    inputs: tuple
    formula: str
    output_unit: str
    limitations: str
    operation: object

    def metadata(self):
        return {
            "code": self.code, "version": self.version, "title": self.title,
            "inputs": [{"name": name, "unit": unit} for name, unit in self.inputs],
            "formula": self.formula, "output_unit": self.output_unit,
            "source_type": "general_arithmetic",
            "verification_status": "not_verified_against_contract_or_standard",
            "limitations": self.limitations,
        }


def _line(v):
    raw = v["quantity"] * v["unit_price"]
    return raw.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), [
        ("Unrounded product", raw), ("Rounded line amount (2 places, half up)", raw.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))]


def _volume(v):
    mean = (v["area_start"] + v["area_end"]) / 2
    return mean * v["length"], [("Mean section area (m2)", mean)]


def _markup(v):
    addition = v["direct_cost"] * v["markup_pct"] / 100
    return v["direct_cost"] + addition, [("Markup amount", addition)]


RULES = MappingProxyType({(r.code, r.version): r for r in (
    Rule("OC-COST-001", "1.0.0", "Estimate line amount",
         (("quantity", "item unit"), ("unit_price", "currency/item unit")),
         "quantity * unit_price", "currency",
         "Two decimal places, half up. No taxes, deductions or contract-specific rounding.", _line),
    Rule("OC-EARTH-001", "1.0.0", "Average end area volume",
         (("area_start", "m2"), ("area_end", "m2"), ("length", "m")),
         "(area_start + area_end) / 2 * length", "m3",
         "Single interval, same material and area type; no shrinkage or swell correction. Not a certified payable volume.", _volume),
    Rule("OC-COST-002", "1.0.0", "Direct cost plus user-defined markup",
         (("direct_cost", "currency/item unit"), ("markup_pct", "%")),
         "direct_cost * (1 + markup_pct / 100)", "currency/item unit",
         "Generic markup only. No statutory markup, price approval, resource analysis, discount or taxes. Result is unrounded.", _markup),
)})


def list_rules():
    return [rule.metadata() for rule in RULES.values()]


def evaluate(code, version, inputs):
    rule = RULES.get((code, version))
    if rule is None:
        raise ValueError("Unknown calculation rule or version")
    expected = {name for name, _ in rule.inputs}
    if set(inputs) != expected:
        raise ValueError("Required inputs: " + ", ".join(sorted(expected)))
    with localcontext() as ctx:
        ctx.prec = 60
        values = {key: decimal_value(value) for key, value in inputs.items()}
        result, trace = rule.operation(values)
        return {
            **rule.metadata(),
            "input_values": {k: format(v, "f") for k, v in values.items()},
            "trace": [{"step": name, "value": format(value, "f")} for name, value in trace],
            "result": format(result, "f"),
        }


def line_total(quantity, price):
    return Decimal(evaluate("OC-COST-001", "1.0.0", {
        "quantity": quantity, "unit_price": price})["result"])
