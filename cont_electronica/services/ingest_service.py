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


def _read_excel(file_obj, *, header=0) -> pd.DataFrame:
    """Lee un archivo Excel o CSV y regresa un DataFrame normalizado."""

    if hasattr(file_obj, "seek"):
        file_obj.seek(0)

    nombre = getattr(file_obj, "name", "archivo").lower()
    if nombre.endswith(".csv"):
        df = pd.read_csv(file_obj, dtype=str, header=header)
    else:
        df = pd.read_excel(file_obj, dtype=str, header=header)
    df = df.fillna("")
    return df


def parse_xlsx_catalogo(file_obj) -> IngestionResult:
    """Procesa el layout del catálogo de cuentas."""

    df = _read_excel(file_obj)
    df = _normalizar_columnas_catalogo(df)
    df = _limpiar_catalogo_dataframe(df)
    columnas_requeridas = {"CodAgrup", "NumCta", "Desc", "Nivel", "Natur"}
    errores: List[str] = []
    faltantes = columnas_requeridas - set(df.columns)
    if faltantes:
        df_alt = _extraer_catalogo_con_encabezado_flexible(file_obj)
        if df_alt is not None:
            df = _normalizar_columnas_catalogo(df_alt)
            df = _limpiar_catalogo_dataframe(df)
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


def _extraer_catalogo_con_encabezado_flexible(file_obj) -> pd.DataFrame | None:
    """Intenta detectar el encabezado dentro del archivo cuando no está en la primera fila."""

    df_raw = _read_excel(file_obj, header=None)
    if df_raw.empty:
        return None

    indice_encabezado = _buscar_fila_encabezado_catalogo(df_raw)
    if indice_encabezado is None:
        return None

    encabezados = [str(valor).strip() for valor in df_raw.iloc[indice_encabezado].tolist()]
    data = df_raw.iloc[indice_encabezado + 1 :].copy()
    if not encabezados:
        return None

    data.columns = encabezados
    data = data.loc[:, [col for col in data.columns if str(col).strip() != ""]]
    data = data.loc[:, ~data.columns.duplicated()]
    data = data.fillna("")
    data = data.apply(lambda serie: serie.map(lambda val: str(val).strip()))
    return data.reset_index(drop=True)


def _buscar_fila_encabezado_catalogo(df: pd.DataFrame) -> int | None:
    """Localiza la fila que contiene más coincidencias con los nombres de columnas del SAT."""

    mejores_coincidencias = 0
    mejor_indice: int | None = None
    columnas_oficiales = set(CATALOGO_COLUMN_ALIASES.values())
    for indice, fila in df.iterrows():
        coincidencias = {
            CATALOGO_COLUMN_ALIASES[_slugify_column(valor)]
            for valor in fila.tolist()
            if _slugify_column(valor) in CATALOGO_COLUMN_ALIASES
        }
        if not coincidencias:
            continue
        if coincidencias == columnas_oficiales:
            return indice
        if len(coincidencias) > mejores_coincidencias:
            mejores_coincidencias = len(coincidencias)
            mejor_indice = indice
    if mejores_coincidencias >= 3:
        return mejor_indice
    return None


def _limpiar_catalogo_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Quita filas vacías o encabezados repetidos después de normalizar columnas."""

    df = df.copy()
    for columna in df.columns:
        df[columna] = df[columna].map(lambda valor: str(valor).strip())

    columnas_canonicas = ["CodAgrup", "NumCta", "Desc", "Natur", "Nivel"]
    presentes = [col for col in columnas_canonicas if col in df.columns]
    if not presentes:
        return df

    def _fila_con_datos(fila: pd.Series) -> bool:
        return any(str(valor).strip() for valor in fila)

    df = df[df[presentes].apply(_fila_con_datos, axis=1)]
    df = df[~df[presentes].apply(_fila_parece_encabezado, axis=1)]
    return df.reset_index(drop=True)


def _fila_parece_encabezado(fila: pd.Series) -> bool:
    """Detecta si una fila contiene valores idénticos a los nombres de las columnas."""

    coincidencias = 0
    for nombre, valor in fila.items():
        slug_columna = _slugify_column(nombre)
        slug_valor = _slugify_column(valor)
        if slug_valor and slug_valor == slug_columna:
            coincidencias += 1
    return coincidencias >= 3
