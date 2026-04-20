"""Assinatura RSA das respostas de licença.

As chaves ficam **no PostgreSQL** (tabela `chaves_rsa`). Primeira execução
gera automaticamente o par de 3072 bits e grava. Backup do Postgres cobre tudo.

- Chave PRIVADA: fica só no banco do administrador (nunca sai).
- Chave PÚBLICA: exposta em /api/licenca/public-key e embutida no Mega APS.
"""
from __future__ import annotations
import base64
import json
from typing import Any

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey, RSAPublicKey

from app import db as _db


def _gerar_par_rsa() -> tuple[RSAPrivateKey, RSAPublicKey]:
    priv = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    pub = priv.public_key()
    return priv, pub


_priv: RSAPrivateKey | None = None
_pub: RSAPublicKey | None = None


def init_keys() -> None:
    """Carrega do banco, ou gera e salva na primeira execução.
    Chamado no startup (APÓS db.init_db)."""
    global _priv, _pub
    existente = _db.get_chaves_rsa()
    if existente:
        priv_pem, pub_pem = existente
        _priv = serialization.load_pem_private_key(priv_pem.encode("utf-8"), password=None)  # type: ignore[assignment]
        _pub = serialization.load_pem_public_key(pub_pem.encode("utf-8"))  # type: ignore[assignment]
        return

    priv, pub = _gerar_par_rsa()
    priv_pem = priv.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode("utf-8")
    pub_pem = pub.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")
    _db.salvar_chaves_rsa(priv_pem, pub_pem)
    _priv, _pub = priv, pub


def public_key_pem() -> str:
    assert _pub is not None, "init_keys() não foi chamado"
    return _pub.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")


def assinar_payload(payload: dict[str, Any]) -> dict[str, str]:
    assert _priv is not None, "init_keys() não foi chamado"
    payload_bytes = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    assinatura = _priv.sign(
        payload_bytes,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
        hashes.SHA256(),
    )
    return {
        "payload_b64": base64.b64encode(payload_bytes).decode("ascii"),
        "assinatura_b64": base64.b64encode(assinatura).decode("ascii"),
    }
