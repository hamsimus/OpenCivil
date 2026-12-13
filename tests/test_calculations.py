# SPDX-License-Identifier: GPL-3.0-only
import contextlib
import io
import unittest

from opencivil import asphalt_mass_t, concrete_volume_m3, haulage_cost, main, rebar_mass_kg


class Calculations(unittest.TestCase):
    def test_rebar_16mm(self):
        self.assertAlmostEqual(rebar_mass_kg(16, 100), 157.8336149, places=5)

    def test_rebar_density(self):
        self.assertAlmostEqual(rebar_mass_kg(10, 1, 8000), 0.62831853)

    def test_concrete(self):
        self.assertAlmostEqual(concrete_volume_m3(10, 4, 0.25), 10)

    def test_asphalt(self):
        self.assertAlmostEqual(asphalt_mass_t(1000, 7, 50, 2.4), 840)

    def test_haulage(self):
        self.assertAlmostEqual(haulage_cost(100, 15, 2.5), 3750)

    def test_zero_quantities(self):
        self.assertEqual(rebar_mass_kg(16, 0), 0)
        self.assertEqual(concrete_volume_m3(0, 4, 0.25), 0)
        self.assertEqual(asphalt_mass_t(100, 7, 0, 2.4), 0)
        self.assertEqual(haulage_cost(100, 0, 2.5), 0)

    def test_negative_inputs(self):
        for func, args in [(rebar_mass_kg, (-16, 1)), (concrete_volume_m3, (1, -2, 3)), (asphalt_mass_t, (1, 2, -3, 2.4)), (haulage_cost, (1, 2, -3))]:
            with self.subTest(func=func.__name__), self.assertRaises(ValueError):
                func(*args)

    def test_invalid_density(self):
        with self.assertRaises(ValueError):
            asphalt_mass_t(1, 2, 3, 0)
        with self.assertRaises(ValueError):
            rebar_mass_kg(16, 1, 0)

    def test_nonfinite_and_types(self):
        for value in (float("nan"), float("inf"), True, "1"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                haulage_cost(value, 1, 1)

    def test_overflow(self):
        with self.assertRaises(ValueError):
            concrete_volume_m3(1e308, 1e308, 1)

    def test_cli(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(main(["asphalt", "1000", "7", "50", "2.4"]), 0)
        self.assertEqual(out.getvalue().strip(), "840.000000 t")

    def test_cli_invalid(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            main(["concrete", "-1", "2", "3"])
        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
