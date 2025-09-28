"""Unit tests for the Excel layout helpers.

The Django integration tests ensure the views return downloadable files.  These
unit tests focus on the low-level helpers so we can validate fine details such
as freeze panes, numbering and sheet structure without making HTTP requests.
"""

from __future__ import annotations

import unittest
from io import BytesIO
from typing import Callable

from openpyxl import load_workbook

from common import excel


class ExcelLayoutBuilderTests(unittest.TestCase):
    """Exercise the behaviour of the workbook builder utilities."""

    def _load_from_builder(self, builder: Callable[[], BytesIO]):
        """Load a workbook instance from the provided *builder* callable."""

        workbook_stream = builder()
        return load_workbook(filename=workbook_stream)

    def test_instruction_sheet_is_numbered(self):
        """Every instruction should be enumerated with a human-friendly index."""

        workbook = self._load_from_builder(excel.build_catalog_layout)
        sheet = workbook["Instrucciones"]
        instructions = [value[0] for value in sheet.iter_rows(min_row=4, max_col=1, values_only=True)]
        expected = [f"{idx}. {text}" for idx, text in enumerate(excel.CATALOGO_INSTRUCTIONS, start=1)]
        self.assertEqual(instructions, expected)

    def test_freeze_panes_configuration(self):
        """All sheets should freeze the first three rows to keep headers visible."""

        workbook = self._load_from_builder(excel.build_polizas_layout)
        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            self.assertEqual(sheet.freeze_panes, "A4")

    def test_extra_sheets_have_expected_headers(self):
        """Extra sheets defined for pólizas must mirror the configured headers."""

        workbook = self._load_from_builder(excel.build_polizas_layout)
        for sheet_name, headers in excel.POLIZAS_EXTRA_SHEETS:
            sheet_headers = [cell.value for cell in workbook[sheet_name][3]]
            self.assertEqual(sheet_headers, headers)


if __name__ == "__main__":  # pragma: no cover - manual execution helper
    unittest.main()
