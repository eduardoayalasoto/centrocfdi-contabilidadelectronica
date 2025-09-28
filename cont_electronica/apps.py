"""Configuración de la aplicación cont_electronica."""

from django.apps import AppConfig


class ContElectronicaConfig(AppConfig):
    """Config principal de la app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "cont_electronica"
    verbose_name = "Contabilidad Electrónica"

