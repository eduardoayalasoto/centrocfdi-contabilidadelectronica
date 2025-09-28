"""Pruebas del catálogo de código agrupador."""

from __future__ import annotations

import pandas as pd
from django.test import TestCase

from cont_electronica.services import layouts_service, validacion_service


class CodAgrupadorTest(TestCase):
    """Verifica las reglas de validación del catálogo."""

    def test_rechaza_cod_agrup_inexistente(self) -> None:
        df = pd.DataFrame(
            [
                {
                    "CodAgrup": "999.99",
                    "NumCta": "999",
                    "Desc": "Cuenta fantasma",
                    "Nivel": 1,
                    "Natur": "D",
                }
            ]
        )
        catalogo = layouts_service.get_cod_agrupador_catalog()
        errores = validacion_service.validar_cod_agrupador(df, catalogo["CodAgrup"].tolist())
        self.assertTrue(any("CodAgrup" in error for error in errores))

