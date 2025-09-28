"""Servicios para administrar certificados de sello digital (CSD)."""

from __future__ import annotations

import base64
from dataclasses import dataclass
from typing import Tuple

from cryptography import x509
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.serialization import load_der_private_key
from django.conf import settings


@dataclass(slots=True)
class CSDLoaded:
    """Resultado de cargar un certificado y llave."""

    no_certificado: str
    certificado_b64: str
    private_key: serialization.BaseSerializationEncryption


def _fernet() -> Fernet:
    """Obtiene un objeto Fernet usando la clave de configuración."""

    key = settings.CSD_ENCRYPTION_KEY[:32]
    encoded = base64.urlsafe_b64encode(key)
    return Fernet(encoded)


def load_csd(cer_bytes: bytes, key_bytes: bytes, password: str) -> CSDLoaded:
    """Carga un certificado y llave y obtiene datos esenciales.

    Args:
        cer_bytes: Bytes del archivo .cer en formato DER.
        key_bytes: Bytes de la llave privada .key en formato DER.
        password: Contraseña del CSD.

    Returns:
        CSDLoaded con el número de certificado, certificado en Base64 y objeto llave.
    """

    certificate = x509.load_der_x509_certificate(cer_bytes)
    serial_hex = f"{certificate.serial_number:X}"
    no_certificado = serial_hex.zfill(20)[-20:]
    certificado_b64 = base64.b64encode(cer_bytes).decode("utf-8")

    private_key = load_der_private_key(key_bytes, password.encode("utf-8"))

    return CSDLoaded(no_certificado=no_certificado, certificado_b64=certificado_b64, private_key=private_key)


def sign_cadena_original(cadena: str, private_key) -> str:
    """Genera un sello digital para la cadena original.

    Args:
        cadena: Cadena original generada conforme al estándar SAT.
        private_key: Objeto llave privada retornado por ``load_csd``.

    Returns:
        str: Sello codificado en Base64.
    """

    firma = private_key.sign(cadena.encode("utf-8"), padding.PKCS1v15(), hashes.SHA256())
    return base64.b64encode(firma).decode("utf-8")


def secure_store(*, cer_bytes: bytes, key_bytes: bytes, password: str) -> Tuple[bytes, bytes, bytes]:
    """Cifra los artefactos del CSD para almacenarlos de forma segura.

    Args:
        cer_bytes: Certificado .cer sin cifrar.
        key_bytes: Llave privada .key sin cifrar.
        password: Contraseña en texto plano.

    Returns:
        Tuple con los tres elementos cifrados para su almacenamiento.
    """

    fernet = _fernet()
    encrypted_cer = fernet.encrypt(cer_bytes)
    encrypted_key = fernet.encrypt(key_bytes)
    encrypted_password = fernet.encrypt(password.encode("utf-8"))

    return encrypted_cer, encrypted_key, encrypted_password


def decrypt_csd(encrypted_cer: bytes, encrypted_key: bytes, encrypted_password: bytes) -> Tuple[bytes, bytes, str]:
    """Descifra los artefactos almacenados del CSD."""

    fernet = _fernet()
    cer = fernet.decrypt(encrypted_cer)
    key = fernet.decrypt(encrypted_key)
    password = fernet.decrypt(encrypted_password).decode("utf-8")
    return cer, key, password


