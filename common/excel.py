"""Utility helpers that build SAT accounting Excel layouts in memory.

The SAT (Servicio de Administración Tributaria) defines a series of Excel
layouts that accounting software must follow.  The project used to ship static
files inside ``assets/layouts``.  To keep the layouts up to date and easy to
test we now build them dynamically using :mod:`openpyxl` and expose a tiny API
that returns the resulting ``BytesIO`` objects.

The module is deliberately verbose: every helper includes clear docstrings and
inline comments so that future contributors can understand the intent without
having to reverse engineer the Excel file structure.
"""

from __future__ import annotations

from io import BytesIO
from typing import Iterable, List, Sequence, Tuple

from openpyxl import Workbook
from openpyxl.worksheet.worksheet import Worksheet

# SAT keeps the layout version in the worksheets.  Updating the constant in a
# single place ensures that all generated files stay consistent.
VERSION = "1.3"


def _populate_instructions_sheet(
    ws: Worksheet, layout_name: str, instructions: Sequence[str]
) -> None:
    """Fill the ``Instrucciones`` worksheet with contextual information.

    Parameters
    ----------
    ws:
        The worksheet object that will be mutated in place.
    layout_name:
        Human friendly name for the layout (e.g. ``"Catálogo"``).
    instructions:
        Ordered collection of bullet points with guidance for the user.

    The helper renames the sheet, writes metadata (title + version) and then
    numbers the provided instructions one per row.
    """

    # Ensure the active sheet carries the expected title inside the workbook.
    ws.title = "Instrucciones"

    # Header rows with the layout name and the SAT mandated version marker.
    ws["A1"] = f"Layout de {layout_name}"
    ws["A2"] = "Versión"
    ws["B2"] = VERSION

    # Blank separator row before listing the user instructions.
    ws.append([])

    for idx, instruction in enumerate(instructions, start=1):
        # ``A{n}`` contains the numbered instruction text.
        ws.append([f"{idx}. {instruction}"])



def _populate_layout_sheet(ws: Worksheet, headers: Sequence[str]) -> None:
    """Insert the version row and column headers in a layout worksheet.

    The SAT requires the first row to repeat the version, followed by an empty
    row and the actual column headers.  We centralize that behaviour to keep
    every sheet consistent.
    """

    # First row: ``Versión`` marker and the shared constant.
    ws.append(["Versión", VERSION])

    # Second row: blank spacer to separate metadata from the data grid.
    ws.append([])

    # Third row: the column headers supplied by the caller.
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


def _build_workbook(
    layout_name: str,
    instructions: Sequence[str],
    main_sheet_headers: Sequence[str],
    extra_sheets: Iterable[Tuple[str, Sequence[str]]] | None = None,
) -> BytesIO:
    """Return a workbook with the provided sheets and shared structure.

    Parameters are deliberately explicit so the three public builders remain
    tiny wrappers around this helper.  ``extra_sheets`` allows layouts like
    ``Pólizas`` to ship auxiliary worksheets for transactions, invoices, etc.
    """

    # ``Workbook`` always creates a default sheet.  We repurpose it for the
    # ``Instrucciones`` tab in order to avoid leaving unused worksheets behind.
    workbook = Workbook()
    instructions_ws = workbook.active
    _populate_instructions_sheet(instructions_ws, layout_name, instructions)

    # Main sheet containing the actual data entry grid.
    main_ws = workbook.create_sheet(title=layout_name)
    _populate_layout_sheet(main_ws, main_sheet_headers)

    if extra_sheets:
        for sheet_name, headers in extra_sheets:
            # Each supplementary sheet follows the exact same header template.
            ws = workbook.create_sheet(title=sheet_name)
            _populate_layout_sheet(ws, headers)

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

# Step-by-step guidance shown in the instructions sheet for Catálogo.
CATALOGO_INSTRUCTIONS: List[str] = [
    "Revise la hoja Catálogo: todas las cuentas del SAT ya vienen precargadas para que solo complete la información propia.",
    "Capture primero los datos generales (RFC, Mes, Año, TipoEnvio, NumeroOrden y NumeroTramite) antes de editar las cuentas.",
    "Rellene únicamente las columnas Cuenta, Descripcion, Naturaleza, Nivel, SubcuentaDe, SaldoInicial y SaldoFinal cuando la fila aplique.",
    "Use 'D' para cuentas de naturaleza deudora y 'A' para cuentas acreedoras según el comportamiento contable de la cuenta.",
    "Respete la jerarquía indicada en la columna Nivel y relacione subcuentas con su cuenta padre mediante el campo SubcuentaDe.",
    "Puede eliminar o dejar en blanco las filas que no utilice; el validador ignorará las filas sin datos capturados.",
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

# Guidance entries displayed for the Balanza layout.
BALANZA_INSTRUCTIONS: List[str] = [
    "Complete los datos generales (RFC, Mes, Año, TipoEnvio, NumeroOrden y NumeroTramite) para identificar el envío.",
    "Utilice exactamente los mismos números de cuenta registrados en el catálogo para mantener la trazabilidad.",
    "El saldo inicial debe coincidir con el saldo final del período anterior registrado en el SAT.",
    "Capture los importes con dos decimales y sin separadores de miles para evitar rechazos.",
    "Verifique que el movimiento del período (Debe y Haber) concuerde con la variación entre los saldos inicial y final.",
    "Indique el tipo de envío con 'N' (normal) o 'C' (complementaria) y conserve la evidencia del ajuste cuando sea complementaria.",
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

# Steps displayed in the instruction sheet for the Pólizas layout.
POLIZAS_INSTRUCTIONS: List[str] = [
    "Capture los datos generales (RFC, Mes, Año, TipoEnvio, NumeroOrden y NumeroTramite) en la parte superior de la hoja Pólizas.",
    "Cada póliza debe tener un identificador único (NumUnIdenPol) y una fecha en formato AAAA-MM-DD.",
    "Seleccione el tipo de póliza (Ingreso, Egreso o Diario) conforme al movimiento contable registrado.",
    "Detalle cada movimiento en la hoja Transacciones con el número de cuenta SAT, descripción y montos en Debe/Haber.",
    "Utilice las hojas CompNal y CompExt para asociar comprobantes nacionales o extranjeros con su UUID/TaxID y tipo de cambio.",
    "Los pagos con cheque o transferencia deben describirse en las hojas respectivas para mantener la trazabilidad bancaria.",
]

# Each tuple describes an extra sheet (name + headers) for the Pólizas file.
POLIZAS_EXTRA_SHEETS: List[Tuple[str, List[str]]] = [
    (
        "Transacciones",
        [
            "NumUnIdenPol",
            "NumCta",
            "DesCta",
            "Concepto",
            "Debe",
            "Haber",
        ],
    ),
    (
        "CompNal",
        [
            "NumUnIdenPol",
            "UUID_CFDI",
            "RFC",
            "MontoTotal",
            "Moneda",
            "TipCamb",
        ],
    ),
    (
        "CompExt",
        [
            "NumUnIdenPol",
            "TaxID",
            "NombreExtranjero",
            "PaisDeResidencia",
            "MontoTotal",
            "Moneda",
            "TipCamb",
        ],
    ),
    (
        "Cheque",
        [
            "NumUnIdenPol",
            "Num",
            "Banco",
            "Fecha",
            "Beneficiario",
            "RFC",
            "Monto",
        ],
    ),
    (
        "Transferencia",
        [
            "NumUnIdenPol",
            "BancoOrigen",
            "CuentaOrigen",
            "BancoDestino",
            "CuentaDestino",
            "Fecha",
            "Monto",
        ],
    ),
]


def build_catalog_layout() -> BytesIO:
    """Return an in-memory workbook for the catálogo layout."""
    return _build_workbook(
        layout_name="Catálogo",
        instructions=CATALOGO_INSTRUCTIONS,
        main_sheet_headers=CATALOGO_HEADERS,
    )


def build_balanza_layout() -> BytesIO:
    """Return an in-memory workbook for the balanza layout."""
    return _build_workbook(
        layout_name="Balanza",
        instructions=BALANZA_INSTRUCTIONS,
        main_sheet_headers=BALANZA_HEADERS,
    )


def build_polizas_layout() -> BytesIO:
    """Return an in-memory workbook for the pólizas layout."""
    return _build_workbook(
        layout_name="Pólizas",
        instructions=POLIZAS_INSTRUCTIONS,
        main_sheet_headers=POLIZAS_HEADERS,
        extra_sheets=POLIZAS_EXTRA_SHEETS,
    )
