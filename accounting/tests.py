from io import BytesIO

from django.test import TestCase
from django.urls import reverse
from openpyxl import load_workbook

from common import excel


class LayoutViewsTests(TestCase):
    """Integration-style tests that hit the download views."""

    content_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'

    def _get_workbook(self, url_name: str):
        """Return a workbook instance for the given layout endpoint."""

        # Trigger the HTTP request and perform basic response validations to
        # ensure the view is wired correctly before poking the workbook content.
        response = self.client.get(reverse(url_name))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], self.content_type)
        return load_workbook(filename=BytesIO(response.content))

    def test_catalogo_layout_workbook_structure(self):
        """The catálogo layout should expose the expected sheets and headers."""

        workbook = self._get_workbook('catalogo_layout')
        self.assertIn('Instrucciones', workbook.sheetnames)
        self.assertIn('Catálogo', workbook.sheetnames)

        sheet = workbook['Catálogo']
        self.assertEqual(sheet['A1'].value, 'Versión')
        self.assertEqual(sheet['B1'].value, excel.VERSION)
        headers = [cell.value for cell in sheet[3]]
        self.assertEqual(headers, excel.CATALOGO_HEADERS)

    def test_balanza_layout_workbook_structure(self):
        """The balanza layout must match the SAT required structure."""

        workbook = self._get_workbook('balanza_layout')
        self.assertIn('Instrucciones', workbook.sheetnames)
        self.assertIn('Balanza', workbook.sheetnames)

        sheet = workbook['Balanza']
        self.assertEqual(sheet['A1'].value, 'Versión')
        self.assertEqual(sheet['B1'].value, excel.VERSION)
        headers = [cell.value for cell in sheet[3]]
        self.assertEqual(headers, excel.BALANZA_HEADERS)

    def test_polizas_layout_workbook_structure(self):
        """The pólizas layout must include all auxiliary sheets."""

        workbook = self._get_workbook('polizas_layout')
        self.assertIn('Instrucciones', workbook.sheetnames)
        self.assertIn('Pólizas', workbook.sheetnames)

        sheet = workbook['Pólizas']
        self.assertEqual(sheet['A1'].value, 'Versión')
        self.assertEqual(sheet['B1'].value, excel.VERSION)
        headers = [cell.value for cell in sheet[3]]
        self.assertEqual(headers, excel.POLIZAS_HEADERS)

        extra_sheet_names = {name for name in workbook.sheetnames if name not in {'Instrucciones', 'Pólizas'}}
        expected_extra = {name for name, _ in excel.POLIZAS_EXTRA_SHEETS}
        self.assertSetEqual(extra_sheet_names, expected_extra)

        # Ensure every extra sheet also contains the expected header row.
        for sheet_name, expected_headers in excel.POLIZAS_EXTRA_SHEETS:
            sheet_headers = [cell.value for cell in workbook[sheet_name][3]]
            self.assertEqual(sheet_headers, expected_headers)
