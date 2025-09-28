"""Pruebas sobre generación y validación XSD."""

from __future__ import annotations

import pandas as pd
from django.conf import settings
from django.test import TestCase

from cont_electronica.models import Empresa
from cont_electronica.services import xml_service


class XSDValidationTest(TestCase):
    """Valida que los servicios generen XML compatibles con los XSD locales."""

    def setUp(self) -> None:
        self.empresa = Empresa.objects.create(razon_social="Demo", rfc="AAA010101AAA")

    def test_catalogo_xsd(self) -> None:
        df = pd.DataFrame(
            [
                {
                    "CodAgrup": "100.01",
                    "NumCta": "100",
                    "Desc": "Bancos",
                    "Nivel": 1,
                    "Natur": "D",
                }
            ]
        )
        xml_bytes = xml_service.build_xml_catalogo(
            df,
            empresa=self.empresa,
            mes="01",
            anio=2024,
            rfc=self.empresa.rfc,
            sellar=False,
        )
        xsd_path = settings.BASE_DIR / "assets" / "catalogocuentas_1_3.xsd"
        self.assertEqual(xml_service.validate_against_xsd(xml_bytes, str(xsd_path)), [])

    def test_balanza_detects_error(self) -> None:
        df = pd.DataFrame(
            [
                {
                    "NumCta": "100",
                    "SaldoIni": 100,
                    "Debe": 0,
                    "Haber": 0,
                    "SaldoFin": 90,  # forzamos error
                }
            ]
        )
        xml_bytes = xml_service.build_xml_balanza(
            df,
            empresa=self.empresa,
            mes="01",
            anio=2024,
            tipo_envio="N",
            sellar=False,
        )
        xsd_path = settings.BASE_DIR / "assets" / "balanza_1_3.xsd"
        # Manipulamos XML para romper esquema removiendo atributo requerido
        xml_str = xml_bytes.decode("utf-8").replace("SaldoFin=\"90.00\"", "")
        errores = xml_service.validate_against_xsd(xml_str.encode("utf-8"), str(xsd_path))
        self.assertTrue(errores)

