"""Vistas para manejar el catálogo de cuentas."""

from __future__ import annotations

import base64
from typing import Any

from django.conf import settings
from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views import View

from cont_electronica.forms.upload_forms import CatalogoUploadForm
from cont_electronica.models import Empresa, Procesamiento
from cont_electronica.services import ingest_service, layouts_service, validacion_service, xml_service


class CatalogoView(View):
    """Muestra instrucciones y formulario de carga."""

    template_name = "catalogo.html"

    def get(self, request: HttpRequest) -> HttpResponse:
        form = CatalogoUploadForm()
        return render(request, self.template_name, {"form": form})


class CatalogoUploadView(View):
    """Procesa la carga del catálogo."""

    template_name = "catalogo.html"

    def post(self, request: HttpRequest) -> HttpResponse:
        form = CatalogoUploadForm(request.POST, request.FILES)
        if not form.is_valid():
            messages.error(request, "❌ Revisa los errores del formulario.")
            return render(request, self.template_name, {"form": form})

        empresa: Empresa = form.cleaned_data["empresa"]
        mes = form.cleaned_data["mes"]
        anio = form.cleaned_data["anio"]
        archivo = request.FILES["archivo"]

        ingestion = ingest_service.parse_xlsx_catalogo(archivo)
        errores = list(ingestion.errores)
        errores.extend(validacion_service.reglas_catalogo(ingestion.dataframe, rfc=empresa.rfc, mes=mes, anio=anio))
        catalogo = layouts_service.get_cod_agrupador_catalog()
        errores.extend(validacion_service.validar_cod_agrupador(ingestion.dataframe, catalogo["CodAgrup"].tolist()))

        contexto: dict[str, Any] = {
            "form": form,
            "errores": errores,
            "preview": ingestion.dataframe.head(5).to_dict(orient="records"),
        }

        estado = "ok"
        if errores:
            estado = "error"
            messages.error(request, "❌ El archivo contiene errores. Revisa la lista detallada.")
        else:
            has_csd = bool(empresa.csd_cer and empresa.csd_key and empresa.csd_pass_encrypted)
            try:
                xml_bytes = xml_service.build_xml_catalogo(
                    ingestion.dataframe,
                    empresa=empresa,
                    mes=mes,
                    anio=anio,
                    rfc=empresa.rfc,
                    sellar=has_csd,
                )
                xsd_path = settings.BASE_DIR / "assets" / "catalogocuentas_1_3.xsd"
                violaciones = xml_service.validate_against_xsd(xml_bytes, str(xsd_path))
                if violaciones:
                    estado = "error"
                    contexto["errores"] = violaciones
                    messages.error(request, "❌ El XML no valida contra el XSD. Corrige y reintenta.")
                else:
                    contexto["xml_generado"] = base64.b64encode(xml_bytes).decode("utf-8")
                    contexto["xml_nombre"] = xml_service.build_sat_filename(
                        rfc=empresa.rfc,
                        anio=anio,
                        mes=mes,
                        suffix="CT",
                    )
                    if has_csd:
                        messages.success(request, "✅ XML generado y sellado correctamente.")
                    else:
                        estado = "warning"
                        messages.warning(request, "⚠️ XML generado sin sello. Carga un CSD para sellar automáticamente.")
            except Exception as exc:  # noqa: BLE001
                estado = "error"
                contexto.setdefault("errores", []).append(str(exc))
                messages.error(request, f"❌ Error inesperado: {exc}")

        Procesamiento.objects.create(
            empresa=empresa,
            modulo="catalogo",
            nombre_archivo_subido=archivo.name,
            size_bytes=archivo.size,
            estado=estado,
            resumen={"errores": len(contexto.get("errores", [])), "filas": len(ingestion.dataframe)},
        )

        archivo.close()

        return render(request, self.template_name, contexto)

