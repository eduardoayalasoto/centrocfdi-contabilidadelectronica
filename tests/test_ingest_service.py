"""Tests for the Excel ingestion helpers."""

from __future__ import annotations

from io import BytesIO

import pandas as pd

from cont_electronica.services import ingest_service


def _build_catalogo_layout() -> BytesIO:
    """Create an in-memory Excel file that mimics the SAT layout."""

    datos = {
        "RFC": ["CHM940829HM8"],
        "Mes": [9],
        "Año": [2025],
        "TipoEnvio": ["Ordinario"],
        "CodigoAgrupador": ["180.01"],
        "Cuenta": ["111000"],
        "Descripcion": ["Crédito mercantil"],
        "Naturaleza": ["D"],
        "Nivel": [2],
    }
    df = pd.DataFrame(datos)
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False)
    buffer.seek(0)
    buffer.name = "catalogo.xlsx"  # type: ignore[attr-defined]
    return buffer


def _build_catalogo_layout_with_metadata() -> BytesIO:
    """Build a layout with filas de cabecera y metadatos antes de la tabla."""

    filas = [
        ["Versión", "1.3", "", "", "", "", "", "", ""],
        ["", "", "", "", "", "", "", "", ""],
        [
            "RFC",
            "Mes",
            "Año",
            "TipoEnvio",
            "CodigoAgrupador",
            "Cuenta",
            "Descripcion",
            "Naturaleza",
            "Nivel",
        ],
        [
            "CHM940829HM8",
            "9",
            "2025",
            "Ordinario",
            "180.01",
            "111000",
            "Crédito mercantil",
            "D",
            "2",
        ],
    ]
    df = pd.DataFrame(filas)
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, header=False)
    buffer.seek(0)
    buffer.name = "catalogo.xlsx"  # type: ignore[attr-defined]
    return buffer


def test_parse_catalogo_accepts_sat_headers() -> None:
    """Layouts descargados del SAT deben ingresar sin errores de columnas."""

    archivo = _build_catalogo_layout()
    ingestion = ingest_service.parse_xlsx_catalogo(archivo)

    assert ingestion.errores == []
    dataframe = ingestion.dataframe
    for columna in ["CodAgrup", "NumCta", "Desc", "Natur", "Nivel"]:
        assert columna in dataframe.columns

    primera_fila = dataframe.iloc[0]
    assert primera_fila["CodAgrup"] == "180.01"
    assert primera_fila["NumCta"] == "111000"
    assert primera_fila["Desc"] == "Crédito mercantil"
    assert primera_fila["Natur"] == "D"
    assert str(primera_fila["Nivel"]) == "2"


def test_parse_catalogo_detects_header_with_metadata_rows() -> None:
    """Los layouts con filas de versión deben detectarse y normalizarse."""

    archivo = _build_catalogo_layout_with_metadata()
    ingestion = ingest_service.parse_xlsx_catalogo(archivo)

    assert ingestion.errores == []
    dataframe = ingestion.dataframe
    assert "CodAgrup" in dataframe.columns
    assert "NumCta" in dataframe.columns
    assert len(dataframe) == 1
    assert dataframe.iloc[0]["NumCta"] == "111000"
    assert dataframe.iloc[0]["CodAgrup"] == "180.01"
