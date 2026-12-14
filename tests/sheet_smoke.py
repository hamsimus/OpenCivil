# SPDX-License-Identifier: GPL-3.0-only
import unittest
from io import BytesIO, StringIO
from local_sheet import Workbook, coefficients, comparison_report, load_workbook


class LocalSheet(unittest.TestCase):
    def test_range_and_literal_export(self):
        sample = Workbook()
        for value in ("2,5", 0, "=1+2"):
            sample.active.append([value])
        data = BytesIO()
        sample.save(data)
        self.assertEqual(coefficients(data, "Sheet", "A1:A2"), "2.5\n0")
        for cells in ("A1:A3", "A1:B2", "A1:A501", "A4:A5"):
            with self.assertRaises(ValueError):
                coefficients(data, "Sheet", cells)
        row = "\t".join(["'=1+2"]*16)
        result = comparison_report(StringIO(row+"\n"+row))
        out = BytesIO()
        result.save(out)
        cell = load_workbook(out).active["E2"]
        self.assertEqual((cell.value, cell.data_type), ("=1+2", "s"))
