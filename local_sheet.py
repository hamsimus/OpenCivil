# SPDX-License-Identifier: GPL-3.0-only
"""Offline bridge for trusted synthetic workbooks and Studio comparison reports."""
import argparse
import csv
from pathlib import Path
from zipfile import ZipFile

from openpyxl import Workbook, load_workbook
from openpyxl.utils.cell import range_boundaries

from calculation_registry import decimal_text


def coefficients(source, sheet, cells):
    left, top, right, bottom = range_boundaries(cells)
    if (not all((left, top, right, bottom)) or left != right or left > 16384
            or bottom > 1048576 or not 1 <= bottom-top+1 <= 500):
        raise ValueError("Select 1–500 cells in one column")
    with ZipFile(source) as archive:
        if sum(entry.file_size for entry in archive.infolist()) > 20_000_000:
            raise ValueError("Workbook exceeds expanded size limit")
    book = load_workbook(source, read_only=True, data_only=False, keep_links=False)
    try:
        values = []
        for (cell,) in book[sheet].iter_rows(min_row=top, max_row=bottom, min_col=left, max_col=left):
            if cell.data_type not in ("n", "s") or cell.value is None:
                raise ValueError("Expected literal coefficients")
            value = decimal_text(str(cell.value).replace(",", "."))
            values.append("0" if value.startswith("-") and float(value) == 0 else value)
        if len(values) != bottom-top+1:
            raise ValueError("Incomplete range")
        return "\n".join(values)
    finally:
        book.close()


def comparison_report(stream):
    book = Workbook()
    sheet = book.active
    sheet.title = "Mukayese"
    sheet.freeze_panes = "A2"
    for index, fields in enumerate(csv.reader(stream, delimiter="\t", quoting=csv.QUOTE_NONE), 1):
        if len(fields) != 16 or index > 100001:
            raise ValueError("Expected a Studio comparison report")
        for col, text in enumerate(fields, 1):
            if index > 1 and col in (2, 5, 6):
                text = text.removeprefix("'")
            cell = sheet.cell(index, col, text)
            cell.data_type = "s"  # Keep exact decimals and never turn labels into formulas.
    return book


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--sheet")
    parser.add_argument("--cells")
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(Path(__file__).resolve().parent):
        parser.error("Write outside the repository")
    pair = args.source.suffix.lower(), args.output.suffix.lower()
    if pair == (".xlsx", ".txt") and args.sheet and args.cells:
        result = coefficients(args.source, args.sheet, args.cells)
        with args.output.open("x", encoding="utf8") as stream:
            stream.write(result)
    elif pair == (".tsv", ".xlsx"):
        with args.source.open(encoding="utf-8-sig", newline="") as stream:
            report = comparison_report(stream)
        with args.output.open("xb") as stream:
            report.save(stream)
    else:
        parser.error("Use .xlsx to .txt with --sheet and --cells or .tsv to .xlsx")
