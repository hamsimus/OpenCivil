# SPDX-License-Identifier: GPL-3.0-only
import unittest
from decimal import Decimal
from unit_price_analysis import analyze_unit_price


def row(category="material", coefficient="1", rate="1", **kwargs):
    return dict(code="DEMO", unit="kg", source="Synthetic", category=category,
                coefficient=coefficient, rate=rate, **kwargs)


class UnitPriceTests(unittest.TestCase):
    def test_multi_resource_breakdown(self):
        r = analyze_unit_price([row(coefficient="100",rate="25"),
            row("labor","2","250"),row("equipment","0.5","1200")], "25")
        self.assertEqual(Decimal(r["direct_cost"]),Decimal("3600"))
        self.assertEqual(Decimal(r["markup_amount"]),Decimal("900"))
        self.assertEqual(r["proposed_unit_price"],"4500.00")
        self.assertEqual(Decimal(r["category_totals"]["equipment"]),Decimal("600"))
        self.assertEqual(len(r["lines"]),3)

    def test_final_rounding_only(self):
        r=analyze_unit_price([row(rate="0.005"),row(rate="0.005")],"0")
        self.assertEqual(r["proposed_unit_price"],"0.01")

    def test_zero_and_fractional_markup(self):
        self.assertEqual(analyze_unit_price([row(coefficient="0")],"0")["proposed_unit_price"],"0.00")
        self.assertEqual(analyze_unit_price([row(rate="100")],"12.5")["proposed_unit_price"],"112.50")

    def test_invalid(self):
        for rows, markup in [([], "0"), ([row("invalid")],"0"),
                ([row(rate="-1")],"0"), ([row(coefficient="NaN")],"0"),
                ([row()],"-1")]:
            with self.subTest(rows=rows, markup=markup), self.assertRaises(ValueError):
                analyze_unit_price(rows,markup)

    def test_missing_source(self):
        data=row()
        data["source"]=" "
        with self.assertRaises(ValueError):
            analyze_unit_price([data],"0")


if __name__ == "__main__":
    unittest.main()
