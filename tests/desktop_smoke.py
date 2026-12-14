# SPDX-License-Identifier: GPL-3.0-only
"""Run separately from core tests; requires PySide6 and a Qt platform."""
import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication
from desktop import MainWindow


class DesktopSmoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = MainWindow()

    def tearDown(self):
        self.window.close()

    def test_samples_and_navigation(self):
        expected = ["157.833615 kg", "10.000000 m³", "840.000000 t", "3750.000000 currency units"]
        for index, value in enumerate(expected):
            with self.subTest(index=index):
                self.window.navigation.setCurrentRow(index)
                page = self.window.pages.currentWidget()
                page.calculate()
                self.assertEqual(page.result.text(), value)
                self.assertEqual(page.error.text(), "")

    def test_invalid_and_stale_results(self):
        page = self.window.pages.widget(1)
        page.calculate()
        page.inputs[0].setText("-5")
        self.assertEqual(page.result.text(), "—")
        page.calculate()
        self.assertTrue(page.error.text())
        self.assertEqual(page.result.text(), "—")
        page.reset()
        self.assertEqual(page.inputs[0].text(), "10")
        self.assertEqual(page.error.text(), "")

    def test_decimal_comma(self):
        page = self.window.pages.widget(1)
        page.inputs[2].setText("0,5")
        page.calculate()
        self.assertEqual(page.result.text(), "20.000000 m³")


if __name__ == "__main__":
    unittest.main()
