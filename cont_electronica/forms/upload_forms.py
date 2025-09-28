"""Formularios de carga para los módulos de contabilidad electrónica."""

from __future__ import annotations

from django import forms

from cont_electronica.models import Empresa


class BaseUploadForm(forms.Form):
    """Formulario base con metadatos compartidos."""

    empresa = forms.ModelChoiceField(queryset=Empresa.objects.all())
    anio = forms.IntegerField(label="Año", min_value=2015, max_value=2099)
    mes = forms.CharField(label="Mes", max_length=2)
    archivo = forms.FileField(label="Archivo layout")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["empresa"].queryset = Empresa.objects.all()

    def clean_mes(self) -> str:
        mes = self.cleaned_data["mes"]
        if mes not in {f"{i:02d}" for i in range(1, 13)}:
            raise forms.ValidationError("❌ Mes inválido. Use un valor entre 01 y 12.")
        return mes

    def clean_archivo(self):
        archivo = self.cleaned_data["archivo"]
        if archivo.size > 40 * 1024 * 1024:
            raise forms.ValidationError("❌ El archivo excede el límite de 40 MB.")
        return archivo


class CatalogoUploadForm(BaseUploadForm):
    """Formulario específico para catálogo."""

    pass


class BalanzaUploadForm(BaseUploadForm):
    """Formulario para balanza de comprobación."""

    tipo_envio = forms.ChoiceField(choices=[("N", "Normal"), ("C", "Complementaria")])
    fecha_modificacion = forms.DateField(
        label="Fecha de modificación",
        required=False,
        input_formats=["%d/%m/%Y"],
        widget=forms.TextInput(attrs={"placeholder": "DD/MM/AAAA"}),
    )


class PolizasUploadForm(BaseUploadForm):
    """Formulario para pólizas y auxiliares."""

    tipo = forms.ChoiceField(
        label="Tipo de auxiliar",
        choices=[("polizas", "Pólizas"), ("aux_folios", "Auxiliar de folios"), ("aux_cuentas", "Auxiliar de cuentas")],
    )

