"""Servicios de ingestión para layouts del SAT."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import pandas as pd
import unicodedata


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
    df = _normalizar_columnas_catalogo(df)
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

CATALOGO_COLUMN_ALIASES: Dict[str, str] = {
    "codagrup": "CodAgrup",
    "codigoagrup": "CodAgrup",
    "codigoagrupador": "CodAgrup",
    "codagrupador": "CodAgrup",
    "numcta": "NumCta",
    "numerocuenta": "NumCta",
    "cuenta": "NumCta",
    "descripcion": "Desc",
    "des": "Desc",
    "natur": "Natur",
    "naturaleza": "Natur",
    "nivel": "Nivel",
}


def _slugify_column(nombre: str) -> str:
    """Normaliza nombres de columna para poder comparar variantes."""

    nombre = str(nombre).strip()
    normalized = unicodedata.normalize("NFKD", nombre)
    ascii_name = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    ascii_name = ascii_name.lower().replace(" ", "").replace("_", "")
    ascii_name = ascii_name.replace(".", "")
    return ascii_name


def _normalizar_columnas_catalogo(df: pd.DataFrame) -> pd.DataFrame:
    """Renombra columnas comunes del layout de catálogo a sus llaves oficiales."""

    renombres: Dict[str, str] = {}
    for columna in df.columns:
        slug = _slugify_column(columna)
        if slug in CATALOGO_COLUMN_ALIASES:
            renombres[columna] = CATALOGO_COLUMN_ALIASES[slug]
    if renombres:
        df = df.rename(columns=renombres)
    return df
