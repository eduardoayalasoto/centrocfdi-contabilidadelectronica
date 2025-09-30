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


# Column names used in the Catálogo layout sheet.
CATALOGO_HEADERS: List[str] = [
    "RFC",
    "Mes",
    "Año",
    "TipoEnvio",
    "NumeroOrden",
    "NumeroTramite",
    "CodigoAgrupador",
    "Cuenta",
    "Descripcion",
    "Naturaleza",
    "Nivel",
    "SubcuentaDe",
    "SaldoInicial",
    "SaldoFinal",
]

# Column names used in the Balanza (trial balance) layout sheet.
BALANZA_HEADERS: List[str] = [
    "RFC",
    "Mes",
    "Año",
    "TipoEnvio",
    "NumeroOrden",
    "NumeroTramite",
    "NumCta",
    "SaldoInicial",
    "Debe",
    "Haber",
    "SaldoFinal",
]

# Column names used for the main Pólizas sheet.
POLIZAS_HEADERS: List[str] = [
    "RFC",
    "Mes",
    "Año",
    "TipoEnvio",
    "NumeroOrden",
    "NumeroTramite",
    "NumUnIdenPol",
    "Fecha",
    "Concepto",
    "TipoPoliza",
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
