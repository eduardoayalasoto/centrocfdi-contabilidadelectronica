"""Servicios para generar layouts descargables en Excel."""

from __future__ import annotations

from io import BytesIO

import pandas as pd
from django.conf import settings
from openpyxl import load_workbook

from common import excel


def get_cod_agrupador_catalog() -> pd.DataFrame:
    """Carga el catálogo oficial del SAT desde assets."""

    return pd.read_csv(settings.COD_AGRUPADOR_PATH, dtype=str, keep_default_na=False)


def build_layout_catalogo_preloaded_codagrup() -> bytes:
    """Genera un XLSX del catálogo precargado con el código agrupador."""

    workbook_stream = excel.build_catalog_layout()
    workbook_stream.seek(0)
    workbook = load_workbook(workbook_stream)
    sheet = workbook["Catálogo"]

    catalogo = get_cod_agrupador_catalog()
    for _, row in catalogo.iterrows():
        sheet.append(
            [
                "",  # RFC
                "",  # Mes
                "",  # Año
                "",  # TipoEnvio
                "",  # NumeroOrden
                "",  # NumeroTramite
                row.get("CodAgrup", ""),
                "",  # Cuenta
                row.get("Descripcion", ""),
                "",  # Naturaleza
                row.get("Nivel", ""),
                "",  # SubcuentaDe
                "",  # SaldoInicial
                "",  # SaldoFinal
            ]
        )

    output = BytesIO()
    workbook.save(output)
    output.seek(0)
    return output.read()


def build_layout_balanza() -> bytes:
    """Genera un XLSX con layout de balanza de comprobación."""

    workbook_stream = excel.build_balanza_layout()
    workbook_stream.seek(0)
    return workbook_stream.read()


def build_layout_polizas_y_auxiliares() -> bytes:
    """Genera un XLSX con el layout actualizado de pólizas."""

    workbook_stream = excel.build_polizas_layout()
    workbook_stream.seek(0)
    return workbook_stream.read()

