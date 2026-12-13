# SPDX-License-Identifier: GPL-3.0-only
"""OpenCivil desktop preview: quantity estimates using the tested core."""
import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QFormLayout, QFrame, QHBoxLayout, QLabel, QLineEdit,
    QListWidget, QMainWindow, QPushButton, QStackedWidget, QVBoxLayout, QWidget,
)

from opencivil import asphalt_mass_t, concrete_volume_m3, haulage_cost, rebar_mass_kg


# All sample values are illustrative, not project-specific recommendations.
MODULES = (
    ("Reinforcement", rebar_mass_kg,
     (("Nominal diameter (mm)", "16"), ("Total bar length (m)", "100"),
      ("Steel density (kg/m³)", "7850")), "kg",
     "π × (diameter / 1000)² / 4 × length × density",
     "Nominal circular section. Laps, bends, waste and tolerances are excluded unless included in total length."),
    ("Concrete", concrete_volume_m3,
     (("Length (m)", "10"), ("Width (m)", "4"), ("Depth (m)", "0.25")), "m³",
     "Length × width × depth",
     "Gross rectangular volume; openings and voids are not deducted."),
    ("Asphalt", asphalt_mass_t,
     (("Length (m)", "1000"), ("Width (m)", "7"), ("Compacted thickness (mm)", "50"),
      ("Compacted density (t/m³)", "2.4")), "t",
     "Length × width × (thickness / 1000) × density",
     "Use the project-specific compacted density. No additional loss or compaction allowance is applied."),
    ("Haulage", haulage_cost,
     (("Mass (t)", "100"), ("Distance (km)", "15"), ("Rate (currency units/t·km)", "2.5")),
     "currency units", "Mass × distance × rate",
     "Simple tonne-kilometre estimate, not a contract-specific formula. Excludes taxes, fixed charges and return trips."),
)


class CalculatorPage(QWidget):
    def __init__(self, module, parent=None):
        super().__init__(parent)
        name, self.calculate_fn, fields, self.unit, formula, assumptions = module
        self.defaults = tuple(default for _, default in fields)
        layout = QVBoxLayout(self)
        title = QLabel(name)
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        intro = QLabel("Enter quantities in the units shown. Decimal point or comma is accepted; do not use thousands separators.")
        intro.setWordWrap(True)
        layout.addWidget(intro)
        form = QFormLayout()
        self.inputs = []
        for label, default in fields:
            edit = QLineEdit(default)
            edit.setAccessibleName(label)
            edit.setClearButtonEnabled(True)
            edit.returnPressed.connect(self.calculate)
            edit.textChanged.connect(self.clear_result)
            form.addRow(label, edit)
            self.inputs.append(edit)
        layout.addLayout(form)
        buttons = QHBoxLayout()
        calculate = QPushButton("Calculate")
        calculate.setObjectName("primaryButton")
        calculate.clicked.connect(self.calculate)
        reset = QPushButton("Reset sample")
        reset.clicked.connect(self.reset)
        buttons.addWidget(calculate)
        buttons.addWidget(reset)
        buttons.addStretch()
        layout.addLayout(buttons)
        result_card = QFrame()
        result_card.setObjectName("resultCard")
        card_layout = QVBoxLayout(result_card)
        card_layout.addWidget(QLabel("ESTIMATED RESULT"))
        self.result = QLabel("—")
        self.result.setObjectName("resultValue")
        self.result.setWordWrap(True)
        self.result.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        card_layout.addWidget(self.result)
        layout.addWidget(result_card)
        self.error = QLabel("")
        self.error.setObjectName("errorLabel")
        self.error.setWordWrap(True)
        layout.addWidget(self.error)
        for heading, body in (("Formula", formula), ("Assumptions & limitations", assumptions)):
            caption = QLabel(heading)
            caption.setObjectName("sectionTitle")
            detail = QLabel(body)
            detail.setWordWrap(True)
            layout.addWidget(caption)
            layout.addWidget(detail)
        layout.addStretch()

    def clear_result(self, *_):
        self.result.setText("—")
        self.error.clear()

    def reset(self):
        for edit, default in zip(self.inputs, self.defaults):
            edit.setText(default)
        self.clear_result()

    def calculate(self, *_):
        self.clear_result()
        try:
            values = [float(edit.text().strip().replace(",", ".")) for edit in self.inputs]
            result = self.calculate_fn(*values)
        except (ValueError, OverflowError) as exc:
            self.error.setText(f"Invalid input: {exc}")
            return
        self.result.setText(f"{result:.6f} {self.unit}")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("OpenCivil | Engineering toolkit")
        self.resize(940, 680)
        self.setMinimumSize(720, 560)
        root = QWidget()
        outer = QVBoxLayout(root)
        outer.setContentsMargins(20, 18, 20, 14)
        title = QLabel("OpenCivil")
        title.setObjectName("brand")
        outer.addWidget(title)
        subtitle = QLabel("CIVIL & INFRASTRUCTURE ENGINEERING  /  DESKTOP PREVIEW")
        subtitle.setObjectName("subtitle")
        outer.addWidget(subtitle)
        row = QHBoxLayout()
        self.navigation = QListWidget()
        self.navigation.setFixedWidth(190)
        self.pages = QStackedWidget()
        for module in MODULES:
            self.navigation.addItem(module[0])
            self.pages.addWidget(CalculatorPage(module))
        self.navigation.currentRowChanged.connect(self.pages.setCurrentIndex)
        self.navigation.setCurrentRow(0)
        row.addWidget(self.navigation)
        row.addWidget(self.pages, 1)
        outer.addLayout(row, 1)
        footer = QLabel("Development preview • Quantity estimates only • GPL-3.0-only • No warranty")
        footer.setWordWrap(True)
        outer.addWidget(footer)
        self.setCentralWidget(root)
        self.setStyleSheet("""
            QWidget { background: #f3f6fa; color: #192d40; font-size: 14px; }
            QLabel#brand { font-size: 32px; font-weight: 700; color: #173b53; }
            QLabel#subtitle { color: #50677a; font-size: 12px; }
            QLabel#pageTitle { font-size: 23px; font-weight: 600; }
            QLabel#sectionTitle { font-weight: 600; }
            QListWidget { background: #e5edf3; border: 1px solid #c6d4df; border-radius: 8px; padding: 6px; }
            QListWidget::item { padding: 13px 9px; border-radius: 5px; }
            QListWidget::item:selected { background: #1a526b; color: white; }
            QLineEdit { background: white; border: 1px solid #b3c6d4; border-radius: 5px; padding: 8px; }
            QPushButton { background: #e0e9ef; border: 1px solid #b3c6d4; border-radius: 6px; padding: 9px 16px; }
            QPushButton#primaryButton { background: #176779; color: white; border: none; font-weight: 600; }
            QPushButton:focus, QLineEdit:focus { border: 2px solid #247b9c; }
            QFrame#resultCard { background: #e3f1f1; border: 1px solid #9ac9c9; border-radius: 8px; }
            QFrame#resultCard QLabel { background: transparent; }
            QLabel#resultValue { font-size: 27px; font-weight: 700; color: #155668; }
            QLabel#errorLabel { color: #9a2935; }
        """)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
