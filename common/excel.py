"""Utility helpers that build SAT accounting Excel layouts in memory.

The SAT (Servicio de Administración Tributaria) defines a series of Excel
layouts that accounting software must follow.  The project used to ship static
files inside ``assets/layouts``.  To keep the layouts up to date and easy to
test we now build them dynamically using :mod:`openpyxl` and expose a tiny API
that returns the resulting ``BytesIO`` objects.

The module used to generate auxiliary worksheets with instructions and metadata
rows.  The SAT layouts now expect a single worksheet per file with only the
column headers on the first row, so the helpers were simplified accordingly.
"""

from __future__ import annotations

from io import BytesIO
from typing import List, Sequence

from openpyxl import Workbook
from openpyxl.worksheet.worksheet import Worksheet

def _populate_layout_sheet(ws: Worksheet, headers: Sequence[str]) -> None:
    """Write the column headers for a layout worksheet."""

    ws.append(list(headers))



def _workbook_to_bytes(workbook: Workbook) -> BytesIO:
    """Serialize a workbook instance to an in-memory ``BytesIO``.

    ``openpyxl`` expects file-like objects positioned at the beginning.  After
    saving we ``seek(0)`` so that any consumer can immediately read the bytes.
    """

    output = BytesIO()
    workbook.save(output)
    output.seek(0)
    return output


def _build_workbook(layout_name: str, main_sheet_headers: Sequence[str]) -> BytesIO:
    """Return a workbook that only contains the main layout worksheet."""

    # ``Workbook`` always creates a default sheet.  We rename it to match the
    # layout and populate the column headers in the first row.
    workbook = Workbook()
    main_ws = workbook.active
    main_ws.title = layout_name
    _populate_layout_sheet(main_ws, main_sheet_headers)

    return _workbook_to_bytes(workbook)


# Human friendly help text displayed next to each download button in the
# ``LayoutsView`` landing page.  They summarise the main characteristics of the
# generated files so that users know what to expect before downloading.
CATALOGO_INSTRUCTIONS: List[str] = [
    "RFC, Mes y Año se completan automáticamente al generar el XML.",
    "CodAgrup viene precargado según el catálogo publicado por el SAT.",
    "Solo captura NumCta, Descripción, Naturaleza y Nivel de la cuenta.",
]

BALANZA_INSTRUCTIONS: List[str] = [
    "Incluye columnas oficiales para saldos iniciales, debe, haber y fin.",
    "TipoEnvio ya está configurado para normal; ajusta a C si es complementaria.",
    "Respeta el formato numérico con dos decimales para evitar rechazos.",
]

POLIZAS_INSTRUCTIONS: List[str] = [
    "Contiene hojas para pólizas, folios y auxiliares con la estructura SAT.",
    "Puedes registrar UUID de CFDI en las columnas de auxiliares vinculadas.",
    "Recuerda capturar el RFC tercero cuando se registran movimientos con terceros.",
]

# Column names used in the Catálogo layout sheet.  They mirror the XML attributes
# used by ``Catalogo`` and ``Ctas`` in the SAT schema.
CATALOGO_HEADERS: List[str] = [
    "RFC",
    "Mes",
    "Anio",
    "CodAgrup",
    "NumCta",
    "Desc",
    "Natur",
    "Nivel",
    "SubCtaDe",
]

# Column names used in the Balanza (trial balance) layout sheet.
BALANZA_HEADERS: List[str] = [
    "RFC",
    "Mes",
    "Anio",
    "TipoEnvio",
    "NumCta",
    "SaldoIni",
    "Debe",
    "Haber",
    "SaldoFin",
]

# Column names used for the main Pólizas sheet.
POLIZAS_HEADERS: List[str] = [
    "RFC",
    "Mes",
    "Anio",
    "TipoSolicitud",
    "NumOrden",
    "NumTramite",
    "NumUnIdenPol",
    "Fecha",
    "Concepto",
]


def build_catalog_layout() -> BytesIO:
    """Return an in-memory workbook for the catálogo layout."""
    return _build_workbook(
        layout_name="Catálogo",
        main_sheet_headers=CATALOGO_HEADERS,
    )


def build_balanza_layout() -> BytesIO:
    """Return an in-memory workbook for the balanza layout."""
    return _build_workbook(
        layout_name="Balanza",
        main_sheet_headers=BALANZA_HEADERS,
    )


def build_polizas_layout() -> BytesIO:
    """Return an in-memory workbook for the pólizas layout."""
    return _build_workbook(
        layout_name="Pólizas",
        main_sheet_headers=POLIZAS_HEADERS,
    )
