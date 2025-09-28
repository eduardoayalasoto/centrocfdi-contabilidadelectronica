"""Validaciones normativas de los distintos módulos del SAT."""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Iterable, List

import pandas as pd


RFC_PATTERN = re.compile(r"^[A-ZÑ&]{3,4}[0-9]{2}(0[1-9]|1[0-2])(0[1-9]|[12][0-9]|3[01])[A-Z0-9]{2}[0-9A-Z]?")


def reglas_catalogo(df: pd.DataFrame, *, rfc: str, mes: str, anio: int) -> List[str]:
    """Valida el DataFrame del catálogo.

    Args:
        df: Datos normalizados.
        rfc: RFC de la empresa.
        mes: Mes procesado.
        anio: Año procesado.

    Returns:
        Lista de mensajes de error en español.
    """

    errores: List[str] = []
    if not RFC_PATTERN.match(rfc.upper()):
        errores.append(f"❌ RFC inválido '{rfc}': debe cumplir el patrón oficial.")
    if mes not in {f"{i:02d}" for i in range(1, 13)}:
        errores.append(f"❌ Mes '{mes}': use un valor entre 01 y 12.")
    if not (2015 <= int(anio) <= 2099):
        errores.append(f"❌ Año '{anio}': use un valor entre 2015 y 2099.")

    for idx, row in df.iterrows():
        num_cta = str(row.get("NumCta", "")).strip()
        desc = str(row.get("Desc", "")).strip()
        natur = str(row.get("Natur", "")).strip().upper()
        nivel = row.get("Nivel", "")
        cod = str(row.get("CodAgrup", "")).strip()
        if not num_cta:
            errores.append(f"❌ Fila {idx+2}: Campo NumCta vacío. Ejemplo válido: 100-01.")
        if len(desc) == 0:
            errores.append(f"❌ Fila {idx+2}: Campo Desc vacío. Ejemplo válido: 'Caja'.")
        if natur not in {"D", "A"}:
            errores.append(f"❌ Fila {idx+2}: Natur '{natur}' inválido. Use 'D' o 'A'.")
        try:
            if int(nivel) < 1:
                errores.append(f"❌ Fila {idx+2}: Nivel '{nivel}' debe ser >= 1.")
        except ValueError:
            errores.append(f"❌ Fila {idx+2}: Nivel '{nivel}' debe ser numérico.")
        if not cod:
            errores.append(f"❌ Fila {idx+2}: CodAgrup requerido según catálogo SAT.")
    return errores


def reglas_balanza(df: pd.DataFrame, *, mes: str, anio: int, tipo_envio: str) -> List[str]:
    """Valida datos de balanza."""

    errores: List[str] = []
    if mes not in {f"{i:02d}" for i in range(1, 13)}:
        errores.append(f"❌ Mes '{mes}': use un valor entre 01 y 12.")
    if not (2015 <= int(anio) <= 2099):
        errores.append(f"❌ Año '{anio}': use un valor entre 2015 y 2099.")
    if tipo_envio not in {"N", "C"}:
        errores.append(f"❌ TipoEnvio '{tipo_envio}': use 'N' o 'C'.")

    for idx, row in df.iterrows():
        try:
            saldo_ini = Decimal(str(row.get("SaldoIni", "0")))
            debe = Decimal(str(row.get("Debe", "0")))
            haber = Decimal(str(row.get("Haber", "0")))
            saldo_fin = Decimal(str(row.get("SaldoFin", "0")))
        except InvalidOperation as exc:
            errores.append(f"❌ Fila {idx+2}: Valores monetarios inválidos. Detalle: {exc}.")
            continue
        esperado = saldo_ini + debe - haber
        if esperado.quantize(Decimal("0.01")) != saldo_fin.quantize(Decimal("0.01")):
            errores.append(
                "❌ Fila {idx+2}: SaldoFin no cuadra. Regla: SaldoIni + Debe - Haber = SaldoFin (2 decimales)."
            )
    return errores


def reglas_polizas(df: pd.DataFrame) -> List[str]:
    """Valida el layout de pólizas y auxiliares."""

    errores: List[str] = []
    if "Tipo" not in df.columns:
        errores.append("❌ Falta la columna Tipo para identificar la póliza.")
    for idx, row in df.iterrows():
        concepto = str(row.get("Concepto", "")).strip()
        if not concepto:
            errores.append(f"❌ Fila {idx+2}: Concepto vacío. Ejemplo: 'Pago de nómina'.")
    return errores


def validar_cod_agrupador(df: pd.DataFrame, catalogo_cod_agrup: Iterable[str]) -> List[str]:
    """Valida que los códigos agrupadores existan en el catálogo oficial."""

    catalogo = set(catalogo_cod_agrup)
    errores: List[str] = []
    for idx, row in df.iterrows():
        cod = str(row.get("CodAgrup", "")).strip()
        if cod and cod not in catalogo:
            errores.append(f"❌ Fila {idx+2}: CodAgrup '{cod}' no existe en el SAT.")
    return errores

