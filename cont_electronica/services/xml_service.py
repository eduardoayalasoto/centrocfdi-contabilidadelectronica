"""Construcción y validación de XML de contabilidad electrónica SAT."""

from __future__ import annotations

from datetime import datetime
from typing import Tuple

import bleach
import pandas as pd
from lxml import etree

from cont_electronica.domain.exceptions import SelladoError
from cont_electronica.models import Empresa
from cont_electronica.services import csd_service


CATALOGO_NS = "http://www.sat.gob.mx/esquemas/ContabilidadE/1_3/CatalogoCuentas"
BALANZA_NS = "http://www.sat.gob.mx/esquemas/ContabilidadE/1_3/BalanzaComprobacion"
POLIZAS_NS = "http://www.sat.gob.mx/esquemas/ContabilidadE/1_3/PolizasPeriodo"
XSI_NS = "http://www.w3.org/2001/XMLSchema-instance"


def _sanitize(value: str) -> str:
    return bleach.clean(str(value), strip=True)


def _get_csd(empresa: Empresa) -> Tuple[str, str, object] | None:
    if not (empresa.csd_cer and empresa.csd_key and empresa.csd_pass_encrypted):
        return None
    cer, key, password = csd_service.decrypt_csd(empresa.csd_cer, empresa.csd_key, empresa.csd_pass_encrypted)
    loaded = csd_service.load_csd(cer, key, password)
    return loaded.no_certificado, loaded.certificado_b64, loaded.private_key


def build_xml_catalogo(
    df: pd.DataFrame,
    *,
    empresa: Empresa,
    mes: str,
    anio: int,
    rfc: str,
    sellar: bool = True,
) -> bytes:
    """Construye el XML del catálogo de cuentas."""

    nsmap = {None: CATALOGO_NS, "xsi": XSI_NS}
    root = etree.Element("{%s}Catalogo" % CATALOGO_NS, nsmap=nsmap)
    root.set("Version", "1.3")
    root.set("RFC", rfc.upper())
    root.set("Mes", mes)
    root.set("Anio", str(anio))
    root.set("{%s}schemaLocation" % XSI_NS, f"{CATALOGO_NS} catalogocuentas_1_3.xsd")

    for _, row in df.iterrows():
        cuenta = etree.SubElement(root, "{%s}Ctas" % CATALOGO_NS)
        cuenta.set("CodAgrup", _sanitize(row.get("CodAgrup", "")))
        cuenta.set("NumCta", _sanitize(row.get("NumCta", "")))
        cuenta.set("Desc", _sanitize(row.get("Desc", "")))
        cuenta.set("Nivel", str(row.get("Nivel", "")))
        if row.get("SubCtaDe"):
            cuenta.set("SubCtaDe", _sanitize(row.get("SubCtaDe", "")))
        cuenta.set("Natur", _sanitize(str(row.get("Natur", "")).upper()))

    if sellar:
        csd = _get_csd(empresa)
        if not csd:
            raise SelladoError("No hay CSD disponible para sellar el XML.")
        no_cert, cert_b64, private_key = csd
        cadena = _cadena_original_catalogo(root)
        sello = csd_service.sign_cadena_original(cadena, private_key)
        root.set("Sello", sello)
        root.set("noCertificado", no_cert)
        root.set("Certificado", cert_b64)
        del private_key

    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", pretty_print=True)


def build_xml_balanza(
    df: pd.DataFrame,
    *,
    empresa: Empresa,
    mes: str,
    anio: int,
    tipo_envio: str,
    sellar: bool = True,
) -> bytes:
    """Construye el XML de balanza de comprobación."""

    nsmap = {None: BALANZA_NS, "xsi": XSI_NS}
    root = etree.Element("{%s}Balanza" % BALANZA_NS, nsmap=nsmap)
    root.set("Version", "1.3")
    root.set("RFC", empresa.rfc.upper())
    root.set("Mes", mes)
    root.set("Anio", str(anio))
    root.set("TipoEnvio", tipo_envio)
    root.set("{%s}schemaLocation" % XSI_NS, f"{BALANZA_NS} balanza_1_3.xsd")

    for _, row in df.iterrows():
        cuenta = etree.SubElement(root, "{%s}Ctas" % BALANZA_NS)
        cuenta.set("NumCta", _sanitize(row.get("NumCta", "")))
        cuenta.set("SaldoIni", f"{float(row.get('SaldoIni', 0)):.2f}")
        cuenta.set("Debe", f"{float(row.get('Debe', 0)):.2f}")
        cuenta.set("Haber", f"{float(row.get('Haber', 0)):.2f}")
        cuenta.set("SaldoFin", f"{float(row.get('SaldoFin', 0)):.2f}")

    if sellar:
        csd = _get_csd(empresa)
        if not csd:
            raise SelladoError("No hay CSD disponible para sellar el XML.")
        no_cert, cert_b64, private_key = csd
        cadena = _cadena_original_balanza(root)
        sello = csd_service.sign_cadena_original(cadena, private_key)
        root.set("Sello", sello)
        root.set("noCertificado", no_cert)
        root.set("Certificado", cert_b64)
        del private_key

    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", pretty_print=True)


def build_xml_polizas(
    df: pd.DataFrame,
    *,
    empresa: Empresa,
    mes: str,
    anio: int,
    sellar: bool = True,
) -> bytes:
    """Construye el XML de pólizas del período."""

    nsmap = {None: POLIZAS_NS, "xsi": XSI_NS}
    root = etree.Element("{%s}Polizas" % POLIZAS_NS, nsmap=nsmap)
    root.set("Version", "1.3")
    root.set("RFC", empresa.rfc.upper())
    root.set("Mes", mes)
    root.set("Anio", str(anio))
    root.set("TipoSolicitud", "AF")
    root.set("NumOrden", "")
    root.set("NumTramite", "")
    root.set("{%s}schemaLocation" % XSI_NS, f"{POLIZAS_NS} polizas_1_3.xsd")

    for _, row in df.iterrows():
        poliza = etree.SubElement(root, "{%s}Poliza" % POLIZAS_NS)
        poliza.set("NumUnIdenPol", _sanitize(row.get("NumPoliza", "POL0001")))
        poliza.set("Fecha", _fecha_poliza(row.get("Fecha", "01/01/2024")))
        poliza.set("Concepto", _sanitize(row.get("Concepto", "")))

    if sellar:
        csd = _get_csd(empresa)
        if not csd:
            raise SelladoError("No hay CSD disponible para sellar el XML.")
        no_cert, cert_b64, private_key = csd
        cadena = _cadena_original_polizas(root)
        sello = csd_service.sign_cadena_original(cadena, private_key)
        root.set("Sello", sello)
        root.set("noCertificado", no_cert)
        root.set("Certificado", cert_b64)
        del private_key

    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", pretty_print=True)


def _fecha_poliza(valor: str) -> str:
    try:
        return datetime.strptime(valor, "%d/%m/%Y").strftime("%Y-%m-%d")
    except ValueError:
        return datetime.now().strftime("%Y-%m-%d")


def _cadena_original_catalogo(root: etree._Element) -> str:
    partes = ["", root.get("Version", ""), root.get("RFC", ""), root.get("Mes", ""), root.get("Anio", "")]
    for cuenta in root.findall("{%s}Ctas" % CATALOGO_NS):
        partes.extend(
            [
                cuenta.get("CodAgrup", ""),
                cuenta.get("NumCta", ""),
                cuenta.get("Desc", ""),
                cuenta.get("Nivel", ""),
                cuenta.get("Natur", ""),
                cuenta.get("SubCtaDe", ""),
            ]
        )
    partes.append("")
    return "|".join(partes)


def _cadena_original_balanza(root: etree._Element) -> str:
    partes = ["", root.get("Version", ""), root.get("RFC", ""), root.get("Mes", ""), root.get("Anio", ""), root.get("TipoEnvio", "")]
    for cuenta in root.findall("{%s}Ctas" % BALANZA_NS):
        partes.extend(
            [
                cuenta.get("NumCta", ""),
                cuenta.get("SaldoIni", ""),
                cuenta.get("Debe", ""),
                cuenta.get("Haber", ""),
                cuenta.get("SaldoFin", ""),
            ]
        )
    partes.append("")
    return "|".join(partes)


def _cadena_original_polizas(root: etree._Element) -> str:
    partes = ["", root.get("Version", ""), root.get("RFC", ""), root.get("Mes", ""), root.get("Anio", "")]
    for poliza in root.findall("{%s}Poliza" % POLIZAS_NS):
        partes.extend(
            [
                poliza.get("NumUnIdenPol", ""),
                poliza.get("Fecha", ""),
                poliza.get("Concepto", ""),
            ]
        )
    partes.append("")
    return "|".join(partes)


def validate_against_xsd(xml_bytes: bytes, xsd_path: str) -> list[str]:
    """Valida un XML contra un esquema XSD."""

    xml_doc = etree.fromstring(xml_bytes)
    xsd_doc = etree.parse(xsd_path)
    schema = etree.XMLSchema(xsd_doc)
    if schema.validate(xml_doc):
        return []
    return [str(error) for error in schema.error_log]

