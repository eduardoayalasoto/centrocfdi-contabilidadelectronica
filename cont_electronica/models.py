"""Modelos principales del dominio de contabilidad electrónica."""

from __future__ import annotations

from django.db import models


class Empresa(models.Model):
    """Representa una entidad obligada a contabilidad electrónica."""

    rfc = models.CharField("RFC", max_length=13, unique=True)
    razon_social = models.CharField("Razón social", max_length=255)
    csd_cer = models.BinaryField("Certificado CSD", null=True, blank=True, editable=True)
    csd_key = models.BinaryField("Llave privada CSD", null=True, blank=True, editable=True)
    csd_pass_encrypted = models.BinaryField("Contraseña cifrada", null=True, blank=True, editable=True)
    no_certificado = models.CharField("Número de certificado", max_length=20, null=True, blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Empresa"
        verbose_name_plural = "Empresas"

    def __str__(self) -> str:
        return f"{self.razon_social} ({self.rfc})"


class Procesamiento(models.Model):
    """Registro de cada proceso de transformación realizado."""

    MODULO_CHOICES = [
        ("catalogo", "Catálogo"),
        ("balanza", "Balanza"),
        ("polizas", "Pólizas"),
        ("aux_folios", "Auxiliar de folios"),
        ("aux_cuentas", "Auxiliar de cuentas"),
    ]

    ESTADO_CHOICES = [
        ("ok", "Correcto"),
        ("warning", "Advertencia"),
        ("error", "Error"),
    ]

    empresa = models.ForeignKey(Empresa, on_delete=models.CASCADE, related_name="procesamientos")
    modulo = models.CharField(max_length=20, choices=MODULO_CHOICES)
    nombre_archivo_subido = models.CharField(max_length=255)
    size_bytes = models.PositiveBigIntegerField()
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES)
    resumen = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Procesamiento"
        verbose_name_plural = "Procesamientos"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.empresa.rfc} - {self.modulo} ({self.created_at:%d/%m/%Y %H:%M})"

