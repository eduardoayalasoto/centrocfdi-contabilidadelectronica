"""Bitácora de procesamientos."""

from __future__ import annotations

import csv
from datetime import datetime

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views import View

from cont_electronica.models import Procesamiento


class BitacoraView(View):
    """Vista de bitácora con exportación CSV."""

    template_name = "bitacora.html"

    def get(self, request: HttpRequest) -> HttpResponse:
        desde = request.GET.get("desde")
        hasta = request.GET.get("hasta")
        queryset = Procesamiento.objects.all()
        if desde:
            try:
                fecha = datetime.strptime(desde, "%Y-%m-%d")
                queryset = queryset.filter(created_at__date__gte=fecha.date())
            except ValueError:
                pass
        if hasta:
            try:
                fecha = datetime.strptime(hasta, "%Y-%m-%d")
                queryset = queryset.filter(created_at__date__lte=fecha.date())
            except ValueError:
                pass

        if request.GET.get("export") == "csv":
            response = HttpResponse(content_type="text/csv")
            response["Content-Disposition"] = "attachment; filename=bitacora.csv"
            writer = csv.writer(response)
            writer.writerow(["Empresa", "RFC", "Módulo", "Estado", "Archivo", "Tamaño", "Fecha"])
            for proc in queryset:
                writer.writerow(
                    [
                        proc.empresa.razon_social,
                        proc.empresa.rfc,
                        proc.modulo,
                        proc.estado,
                        proc.nombre_archivo_subido,
                        proc.size_bytes,
                        proc.created_at.strftime("%d/%m/%Y %H:%M"),
                    ]
                )
            return response

        return render(
            request,
            self.template_name,
            {
                "procesamientos": queryset[:200],
                "desde": desde,
                "hasta": hasta,
            },
        )

