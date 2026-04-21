"""Endpoints expostos sobre o estado da licença — consumidos pelo frontend."""
from __future__ import annotations
import json
import threading
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.licenca.cliente import (
    SERVIDOR_URL, _get_install_uuid, VERSAO_CLIENTE,
    estado_atual, verificar_agora, segundos_desde_ultimo_check,
)
from app.config import settings

router = APIRouter(prefix="/licenca", tags=["licenca"])

# Arquivo local que indica que o cadastro inicial já foi enviado
_SETUP_PATH = Path("./licenca.setup").resolve()


class CadastroIn(BaseModel):
    ibge: str
    cidade: str
    uf: str | None = None
    cliente_nome: str
    email_contato: str
    telefone: str | None = None
    nome_secretario: str | None = None
    responsavel_instalacao: str | None = None


@router.get("/status")
def status() -> dict:
    """Retorna estado atual da licença.
    Se o último check com o servidor foi há mais de 4 minutos, dispara
    uma reverificação em background (non-blocking) para manter o estado
    atualizado — garantindo que suspensões remotas sejam detectadas em ~5min.
    """
    if segundos_desde_ultimo_check() > 4 * 60:
        threading.Thread(target=verificar_agora, daemon=True, name="licenca-recheck").start()
    est = estado_atual().to_dict()
    est["setup_completo"] = _SETUP_PATH.exists()
    return est


@router.get("/setup-completo")
def setup_completo() -> dict:
    """Indica se o cadastro inicial já foi enviado ao servidor."""
    return {"setup_completo": _SETUP_PATH.exists()}


@router.post("/registrar")
def registrar(body: CadastroIn) -> dict:
    """Envia dados de cadastro do município para o servidor administrador.
    Chamado na tela de primeiro acesso. Atualiza a licença (trial) com
    nome do secretário, responsável, e-mail e telefone.
    """
    from urllib import request as urllib_req, error as urllib_err

    payload = {
        "ibge": body.ibge or settings.municipio_ibge,
        "install_uuid": _get_install_uuid(),
        "versao": VERSAO_CLIENTE,
        "cidade": body.cidade or settings.municipio_nome,
        "uf": body.uf,
        "cliente_nome": body.cliente_nome,
        "email_contato": body.email_contato,
        "telefone": body.telefone,
        "nome_secretario": body.nome_secretario,
        "responsavel_instalacao": body.responsavel_instalacao,
    }

    try:
        req = urllib_req.Request(
            f"{SERVIDOR_URL}/api/licenca/cadastro",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib_req.urlopen(req, timeout=10) as resp:
            resp.read()
    except (urllib_err.URLError, TimeoutError) as e:
        # Salva localmente mesmo sem conexão — tenta enviar no próximo check
        _salvar_pendente(payload)
        _marcar_setup()
        return {"ok": True, "aviso": f"Cadastro salvo localmente (servidor indisponível: {e})"}

    _marcar_setup()
    # Força revalidação para atualizar estado da licença
    verificar_agora()
    return {"ok": True}


def _marcar_setup() -> None:
    try:
        _SETUP_PATH.write_text("ok", encoding="utf-8")
    except Exception:
        pass


def _salvar_pendente(payload: dict) -> None:
    """Salva cadastro pendente para reenvio posterior."""
    try:
        pendente = Path("./licenca.cadastro_pendente").resolve()
        pendente.write_text(json.dumps(payload), encoding="utf-8")
    except Exception:
        pass


@router.post("/revalidar")
def revalidar() -> dict:
    """Força uma nova consulta ao servidor administrador."""
    # Tenta reenviar cadastro pendente se houver
    _tentar_reenvio_pendente()
    est = verificar_agora()
    return est.to_dict()


def _tentar_reenvio_pendente() -> None:
    from urllib import request as urllib_req, error as urllib_err
    pendente = Path("./licenca.cadastro_pendente").resolve()
    if not pendente.exists():
        return
    try:
        payload = json.loads(pendente.read_text(encoding="utf-8"))
        req = urllib_req.Request(
            f"{SERVIDOR_URL}/api/licenca/cadastro",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib_req.urlopen(req, timeout=10) as resp:
            resp.read()
        pendente.unlink(missing_ok=True)
    except Exception:
        pass
