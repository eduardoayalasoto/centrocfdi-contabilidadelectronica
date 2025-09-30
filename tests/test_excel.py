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

    def test_freeze_panes_is_disabled(self):
        """Layouts should not ship with panel locks so users can desplazar libremente."""

        workbook = self._load_from_builder(excel.build_polizas_layout)
        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            self.assertIsNone(sheet.freeze_panes)

    def test_extra_sheets_have_expected_headers(self):
        """Extra sheets defined for pólizas must mirror the configured headers."""

        workbook = self._load_from_builder(excel.build_polizas_layout)
        for sheet_name, headers in excel.POLIZAS_EXTRA_SHEETS:
            sheet_headers = [cell.value for cell in workbook[sheet_name][3]]
            self.assertEqual(sheet_headers, headers)

    def test_catalogo_headers_follow_xsd_fields(self):
        """The catálogo worksheet must expose únicamente los campos obligatorios."""

        workbook = self._load_from_builder(excel.build_catalog_layout)
        headers = [cell.value for cell in workbook["Catálogo"][3]]
        self.assertEqual(headers, excel.CATALOGO_HEADERS)

    def test_balanza_headers_follow_xsd_fields(self):
        """The balanza worksheet should list only the atributos requeridos."""

        workbook = self._load_from_builder(excel.build_balanza_layout)
        headers = [cell.value for cell in workbook["Balanza"][3]]
        self.assertEqual(headers, excel.BALANZA_HEADERS)

    def test_polizas_headers_follow_xsd_fields(self):
        """The pólizas worksheet must align with los campos del esquema XSD."""

        workbook = self._load_from_builder(excel.build_polizas_layout)
        headers = [cell.value for cell in workbook["Pólizas"][3]]
        self.assertEqual(headers, excel.POLIZAS_HEADERS)


if __name__ == "__main__":  # pragma: no cover - manual execution helper
    unittest.main()
