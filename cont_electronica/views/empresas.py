"""Vistas CRUD para empresas y certificados."""

from __future__ import annotations

from typing import Any

from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView

from cont_electronica.forms.empresa_form import EmpresaForm
from cont_electronica.models import Empresa
from cont_electronica.services import csd_service


class EmpresaListView(ListView):
    """Lista de empresas registradas."""

    template_name = "empresas_list.html"
    model = Empresa
    context_object_name = "empresas"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["form"] = EmpresaForm()
        return context


class EmpresaCreateView(View):
    """Crea una empresa nueva."""

    template_name = "empresa_form.html"

    def get(self, request: HttpRequest) -> HttpResponse:
        return render(request, self.template_name, {"form": EmpresaForm()})

    def post(self, request: HttpRequest) -> HttpResponse:
        form = EmpresaForm(request.POST, request.FILES)
        if not form.is_valid():
            messages.error(request, "❌ Corrige los errores del formulario.")
            return render(request, self.template_name, {"form": form})

        empresa = Empresa(
            razon_social=form.cleaned_data["razon_social"],
            rfc=form.cleaned_data["rfc"].upper(),
        )
        self._apply_csd(empresa, form)
        empresa.save()
        messages.success(request, "✅ Empresa creada exitosamente.")
        return redirect(reverse_lazy("empresas"))

    def _apply_csd(self, empresa: Empresa, form: EmpresaForm) -> None:
        cer_file = form.cleaned_data.get("csd_cer")
        key_file = form.cleaned_data.get("csd_key")
        password = form.cleaned_data.get("csd_password")
        if cer_file and key_file and password:
            cer_bytes = cer_file.read()
            key_bytes = key_file.read()
            loaded = csd_service.load_csd(cer_bytes, key_bytes, password)
            encrypted_cer, encrypted_key, encrypted_pass = csd_service.secure_store(
                cer_bytes=cer_bytes, key_bytes=key_bytes, password=password
            )
            empresa.csd_cer = encrypted_cer
            empresa.csd_key = encrypted_key
            empresa.csd_pass_encrypted = encrypted_pass
            empresa.no_certificado = loaded.no_certificado


class EmpresaUpdateView(View):
    """Actualiza una empresa existente."""

    template_name = "empresa_form.html"

    def get(self, request: HttpRequest, pk: int) -> HttpResponse:
        empresa = get_object_or_404(Empresa, pk=pk)
        form = EmpresaForm(instance=empresa)
        return render(request, self.template_name, {"form": form, "empresa": empresa})

    def post(self, request: HttpRequest, pk: int) -> HttpResponse:
        empresa = get_object_or_404(Empresa, pk=pk)
        form = EmpresaForm(request.POST, request.FILES, instance=empresa)
        if not form.is_valid():
            messages.error(request, "❌ Corrige los errores del formulario.")
            return render(request, self.template_name, {"form": form, "empresa": empresa})

        empresa.razon_social = form.cleaned_data["razon_social"]
        empresa.rfc = form.cleaned_data["rfc"].upper()
        self._apply_csd(empresa, form)
        empresa.save()
        messages.success(request, "✅ Empresa actualizada.")
        return redirect(reverse_lazy("empresas"))

    def _apply_csd(self, empresa: Empresa, form: EmpresaForm) -> None:
        cer_file = form.cleaned_data.get("csd_cer")
        key_file = form.cleaned_data.get("csd_key")
        password = form.cleaned_data.get("csd_password")
        if cer_file and key_file and password:
            cer_bytes = cer_file.read()
            key_bytes = key_file.read()
            loaded = csd_service.load_csd(cer_bytes, key_bytes, password)
            encrypted_cer, encrypted_key, encrypted_pass = csd_service.secure_store(
                cer_bytes=cer_bytes, key_bytes=key_bytes, password=password
            )
            empresa.csd_cer = encrypted_cer
            empresa.csd_key = encrypted_key
            empresa.csd_pass_encrypted = encrypted_pass
            empresa.no_certificado = loaded.no_certificado

