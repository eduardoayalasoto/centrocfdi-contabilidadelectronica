"""Vistas para pólizas y auxiliares."""

from __future__ import annotations

import base64
from typing import Any

from django.conf import settings
from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.utils import timezone
from django.views import View

from cont_electronica.forms.upload_forms import PolizasUploadForm
from cont_electronica.models import Empresa, Procesamiento
from cont_electronica.services import ingest_service, validacion_service, xml_service


class PolizasView(View):
    """Renderiza instrucciones para pólizas."""

    template_name = "polizas.html"

    def get(self, request: HttpRequest) -> HttpResponse:
        return render(request, self.template_name, {"form": PolizasUploadForm()})


class PolizasUploadView(View):
    """Procesa cargas de pólizas o auxiliares."""

    template_name = "polizas.html"

    def post(self, request: HttpRequest) -> HttpResponse:
        form = PolizasUploadForm(request.POST, request.FILES)
        if not form.is_valid():
            messages.error(request, "❌ Revisa los errores del formulario.")
            return render(request, self.template_name, {"form": form})

        empresa: Empresa = form.cleaned_data["empresa"]
        mes = form.cleaned_data["mes"]
        anio = form.cleaned_data["anio"]
        tipo = form.cleaned_data["tipo"]
        archivo = request.FILES["archivo"]

        ingestion = ingest_service.parse_xlsx_polizas(archivo)
        errores = list(ingestion.errores)
        errores.extend(validacion_service.reglas_polizas(ingestion.dataframe))

        contexto: dict[str, Any] = {
            "form": form,
            "errores": errores,
            "preview": ingestion.dataframe.head(5).to_dict(orient="records"),
        }

        estado = "ok"
        if errores:
            estado = "error"
            messages.error(request, "❌ El archivo contiene errores.")
        else:
            has_csd = bool(empresa.csd_cer and empresa.csd_key and empresa.csd_pass_encrypted)
            try:
                xml_bytes = xml_service.build_xml_polizas(
                    ingestion.dataframe,
                    empresa=empresa,
                    mes=mes,
                    anio=anio,
                    sellar=has_csd,
                )
                xsd_path = settings.BASE_DIR / "assets" / "PolizasPeriodo_1_3.xsd"
                violaciones = xml_service.validate_against_xsd(xml_bytes, str(xsd_path))
                if violaciones:
                    estado = "error"
                    contexto["errores"] = violaciones
                    messages.error(request, "❌ Violaciones al XSD detectadas.")
                else:
                    contexto["xml_generado"] = base64.b64encode(xml_bytes).decode("utf-8")
                    timestamp = timezone.now().strftime("%Y%m%d%H%M%S")
                    nombre_prefijo = {
                        "polizas": "Polizas",
                        "aux_folios": "AuxFolios",
                        "aux_cuentas": "AuxCtas",
                    }.get(tipo, "Polizas")
                    contexto["xml_nombre"] = f"{nombre_prefijo}_{empresa.rfc}_{anio}{mes}_{timestamp}.xml"
                    if has_csd:
                        messages.success(request, "✅ XML generado y sellado.")
                    else:
                        estado = "warning"
                        messages.warning(request, "⚠️ XML generado sin sello por falta de CSD.")
            except Exception as exc:  # noqa: BLE001
                estado = "error"
                contexto.setdefault("errores", []).append(str(exc))
                messages.error(request, f"❌ Error inesperado: {exc}")

        Procesamiento.objects.create(
            empresa=empresa,
            modulo=tipo,
            nombre_archivo_subido=archivo.name,
            size_bytes=archivo.size,
            estado=estado,
            resumen={"errores": len(contexto.get("errores", [])), "filas": len(ingestion.dataframe)},
        )

        archivo.close()

        return render(request, self.template_name, contexto)

