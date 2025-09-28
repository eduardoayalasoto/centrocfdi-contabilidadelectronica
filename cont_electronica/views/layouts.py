"""Descarga de layouts y guía de uso."""

from __future__ import annotations

from django.http import HttpRequest, HttpResponse
from django.views import View

from cont_electronica.services import layouts_service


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

        return render(request, self.template_name)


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
    """Descarga directa del layout de pólizas y auxiliares."""

    def get(self, request: HttpRequest) -> HttpResponse:  # noqa: D401
        content = layouts_service.build_layout_polizas_y_auxiliares()
        response = HttpResponse(
            content,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = "attachment; filename=polizas_layout.xlsx"
        return response

