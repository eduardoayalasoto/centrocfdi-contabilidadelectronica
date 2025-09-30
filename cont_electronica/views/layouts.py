"""Descarga de layouts y guía de uso."""

from __future__ import annotations

from typing import Dict, Iterable

from django.http import HttpRequest, HttpResponse
from django.views import View

from common import excel
from cont_electronica.services import layouts_service


def _resolve_help_points() -> Dict[str, Iterable[str]]:
    """Return the help bullet points for each layout download option.

    Older deployments may run code that predates the instruction constants
    defined in :mod:`common.excel`.  Accessing the attributes defensively keeps
    the landing page working even if the project hasn't been fully upgraded
    yet, instead of bubbling an :class:`AttributeError` to the user.
    """

    fallback: Dict[str, Iterable[str]] = {
        "catalogo": (),
        "balanza": (),
        "polizas": (),
    }
    attribute_map = {
        "catalogo": "CATALOGO_INSTRUCTIONS",
        "balanza": "BALANZA_INSTRUCTIONS",
        "polizas": "POLIZAS_INSTRUCTIONS",
    }

    help_points: Dict[str, Iterable[str]] = {}
    for key, attr_name in attribute_map.items():
        help_points[key] = getattr(excel, attr_name, fallback[key])

    return help_points


class LayoutsView(View):
    """Permite descargar layouts preconstruidos."""

    template_name = "layouts.html"

    def get(self, request: HttpRequest) -> HttpResponse:
        layout = request.GET.get("layout")
        if layout == "catalogo":
            return LayoutCatalogoDownloadView().get(request)
        if layout == "balanza":
            return LayoutBalanzaDownloadView().get(request)
        if layout == "polizas":
            return LayoutPolizasDownloadView().get(request)

        from django.shortcuts import render

        help_points = _resolve_help_points()

        return render(
            request,
            self.template_name,
            {
                "layout_help_points": help_points,
            },
        )


class LayoutCatalogoDownloadView(View):
    """Descarga directa del layout de catálogo."""

    def get(self, request: HttpRequest) -> HttpResponse:  # noqa: D401
        content = layouts_service.build_layout_catalogo_preloaded_codagrup()
        response = HttpResponse(
            content,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = "attachment; filename=catalogo_layout.xlsx"
        return response


class LayoutBalanzaDownloadView(View):
    """Descarga directa del layout de balanza."""

    def get(self, request: HttpRequest) -> HttpResponse:  # noqa: D401
        content = layouts_service.build_layout_balanza()
        response = HttpResponse(
            content,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = "attachment; filename=balanza_layout.xlsx"
        return response


class LayoutPolizasDownloadView(View):
    """Descarga directa del layout actualizado de pólizas."""

    def get(self, request: HttpRequest) -> HttpResponse:  # noqa: D401
        content = layouts_service.build_layout_polizas_y_auxiliares()
        response = HttpResponse(
            content,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = "attachment; filename=polizas_layout.xlsx"
        return response

