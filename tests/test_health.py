"""Pruebas de salud de endpoints principales."""

from __future__ import annotations

from django.test import Client, TestCase
from django.urls import reverse

from cont_electronica.models import Empresa


class HealthEndpointsTest(TestCase):
    """Valida que los endpoints respondan exitosamente."""

    def setUp(self) -> None:
        self.client = Client()
        Empresa.objects.create(razon_social="Demo", rfc="AAA010101AAA")

    def test_dashboard_ok(self) -> None:
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)

    def test_catalogo_ok(self) -> None:
        response = self.client.get(reverse("catalogo"))
        self.assertContains(response, "Carga de catálogo", status_code=200)

    def test_balanza_ok(self) -> None:
        response = self.client.get(reverse("balanza"))
        self.assertContains(response, "Balanza de comprobación", status_code=200)

    def test_polizas_ok(self) -> None:
        response = self.client.get(reverse("polizas"))
        self.assertContains(response, "Pólizas y auxiliares", status_code=200)

    def test_bitacora_ok(self) -> None:
        response = self.client.get(reverse("bitacora"))
        self.assertEqual(response.status_code, 200)

