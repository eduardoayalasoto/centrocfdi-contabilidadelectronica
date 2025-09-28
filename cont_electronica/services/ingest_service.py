"""Servicios de ingestión para layouts del SAT."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

import pandas as pd


@dataclass(slots=True)
class IngestionResult:
    """Resultado de procesar un archivo."""

    dataframe: pd.DataFrame
    errores: List[str]


def _read_excel(file_obj) -> pd.DataFrame:
    """Lee un archivo Excel o CSV y regresa un DataFrame normalizado."""

    nombre = getattr(file_obj, "name", "archivo")
    if nombre.endswith(".csv"):
        df = pd.read_csv(file_obj, dtype=str)
    else:
        df = pd.read_excel(file_obj, dtype=str)
    df = df.fillna("")
    return df


def parse_xlsx_catalogo(file_obj) -> IngestionResult:
    """Procesa el layout del catálogo de cuentas."""

    df = _read_excel(file_obj)
    columnas_requeridas = {"CodAgrup", "NumCta", "Desc", "Nivel", "Natur"}
    errores: List[str] = []
    faltantes = columnas_requeridas - set(df.columns)
    if faltantes:
        errores.append(f"❌ Columnas faltantes: {', '.join(sorted(faltantes))}")
    return IngestionResult(dataframe=df, errores=errores)


def parse_xlsx_balanza(file_obj) -> IngestionResult:
    """Procesa el layout de balanza."""

    df = _read_excel(file_obj)
    columnas = {"NumCta", "SaldoIni", "Debe", "Haber", "SaldoFin"}
    errores: List[str] = []
    faltantes = columnas - set(df.columns)
    if faltantes:
        errores.append(f"❌ Columnas faltantes: {', '.join(sorted(faltantes))}")
    return IngestionResult(dataframe=df, errores=errores)


def parse_xlsx_polizas(file_obj) -> IngestionResult:
    """Procesa layouts de pólizas o auxiliares."""

    df = _read_excel(file_obj)
    errores: List[str] = []
    if "Concepto" not in df.columns:
        errores.append("❌ Se espera la columna 'Concepto' en el layout de pólizas.")
    return IngestionResult(dataframe=df, errores=errores)

