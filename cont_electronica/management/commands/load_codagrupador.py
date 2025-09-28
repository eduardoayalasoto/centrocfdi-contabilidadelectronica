"""Comando utilitario para mostrar el catálogo de código agrupador."""

from __future__ import annotations

from django.core.management.base import BaseCommand

from cont_electronica.services import layouts_service


class Command(BaseCommand):
    """Imprime un resumen del catálogo CodAgrup."""

    help = "Muestra la cantidad de códigos agrupadores disponibles"

    def handle(self, *args, **options):  # noqa: D401
        catalogo = layouts_service.get_cod_agrupador_catalog()
        self.stdout.write(self.style.SUCCESS(f"CodAgrup cargados: {len(catalogo)}"))

