"""Formularios de gestión de empresas."""

from __future__ import annotations

from django import forms

from cont_electronica.models import Empresa


class EmpresaForm(forms.ModelForm):
    """Formulario para capturar datos y CSD de la empresa."""

    csd_cer = forms.FileField(
        label="Certificado (.cer)",
        required=False,
        help_text="Certificado de sello digital en formato .cer",
    )
    csd_key = forms.FileField(
        label="Llave privada (.key)",
        required=False,
        help_text="Llave privada asociada al certificado",
    )
    csd_password = forms.CharField(
        label="Contraseña del CSD",
        required=False,
        widget=forms.PasswordInput(render_value=True),
    )

    class Meta:
        model = Empresa
        fields = ["razon_social", "rfc"]
        widgets = {
            "razon_social": forms.TextInput(attrs={"placeholder": "Empresa S.A. de C.V."}),
            "rfc": forms.TextInput(attrs={"placeholder": "AAA010101AAA"}),
        }

    def clean(self) -> dict[str, object]:
        data = super().clean()
        if (data.get("csd_cer") and not data.get("csd_key")) or (data.get("csd_key") and not data.get("csd_cer")):
            raise forms.ValidationError("Proporcione el certificado y la llave para cargar el CSD.")
        if data.get("csd_password") and not data.get("csd_cer"):
            raise forms.ValidationError("Para guardar la contraseña es necesario subir el certificado y la llave.")
        return data

