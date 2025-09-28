"""Vista principal con accesos rápidos."""

from __future__ import annotations

from django.views.generic import TemplateView


class DashboardView(TemplateView):
    """Renderiza el tablero inicial."""

    template_name = "dashboard.html"

