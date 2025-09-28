"""Enrutamiento principal de la aplicación."""

from __future__ import annotations

from django.contrib import admin
from django.urls import path

from cont_electronica.views import (
    balanza as balanza_views,
    bitacora as bitacora_views,
    catalogo as catalogo_views,
    dashboard as dashboard_views,
    empresas as empresas_views,
    layouts as layouts_views,
    polizas as polizas_views,
)


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", dashboard_views.DashboardView.as_view(), name="dashboard"),
    path("empresas/", empresas_views.EmpresaListView.as_view(), name="empresas"),
    path("empresas/nueva/", empresas_views.EmpresaCreateView.as_view(), name="empresa-nueva"),
    path("empresas/<int:pk>/editar/", empresas_views.EmpresaUpdateView.as_view(), name="empresa-editar"),
    path("layouts/", layouts_views.LayoutsView.as_view(), name="layouts"),
    path("layouts/catalogo/", layouts_views.LayoutCatalogoDownloadView.as_view(), name="catalogo_layout"),
    path("layouts/balanza/", layouts_views.LayoutBalanzaDownloadView.as_view(), name="balanza_layout"),
    path("layouts/polizas/", layouts_views.LayoutPolizasDownloadView.as_view(), name="polizas_layout"),
    path("catalogo/", catalogo_views.CatalogoView.as_view(), name="catalogo"),
    path("catalogo/upload/", catalogo_views.CatalogoUploadView.as_view(), name="catalogo-upload"),
    path("balanza/", balanza_views.BalanzaView.as_view(), name="balanza"),
    path("balanza/upload/", balanza_views.BalanzaUploadView.as_view(), name="balanza-upload"),
    path("polizas/", polizas_views.PolizasView.as_view(), name="polizas"),
    path("polizas/upload/", polizas_views.PolizasUploadView.as_view(), name="polizas-upload"),
    path("bitacora/", bitacora_views.BitacoraView.as_view(), name="bitacora"),
]

