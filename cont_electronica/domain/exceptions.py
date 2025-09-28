"""Excepciones del dominio de contabilidad electrónica."""

from __future__ import annotations


class ContabilidadElectronicaError(Exception):
    """Error base para la capa de dominio."""


class ValidacionError(ContabilidadElectronicaError):
    """Se lanza cuando los datos no superan las reglas de validación."""


class SelladoError(ContabilidadElectronicaError):
    """Representa errores al sellar XML con CSD."""

