"""Context processors compartidos."""

from __future__ import annotations

from django.conf import settings


def softui_brand(request):  # pylint: disable=unused-argument
    """Expone la marca SoftUI configurada."""

    return {"SOFTUI_BRAND": getattr(settings, "SOFTUI_BRAND", "Centro CFDI")}

