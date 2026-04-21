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
    _reenviar_cadastro_pendente, _CADASTRO_PENDENTE_PATH,
    IBGE_CACHE_PATH, _estado, _lock,
)
from app.config import settings
from app import config_store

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
    if segundos_desde_ultimo_check() > 90:
        threading.Thread(target=verificar_agora, daemon=True, name="licenca-recheck").start()
    est = estado_atual().to_dict()
    est["setup_completo"] = _SETUP_PATH.exists()
    est["versao_atual"] = VERSAO_CLIENTE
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
        # Persiste IBGE e cidade localmente mesmo sem servidor
        ibge_real = body.ibge or settings.municipio_ibge
        if ibge_real and len(ibge_real) >= 6:
            try:
                IBGE_CACHE_PATH.write_text(ibge_real, encoding="utf-8")
            except Exception:
                pass
            if body.cidade:
                try:
                    (IBGE_CACHE_PATH.parent / "licenca.cidade").write_text(body.cidade, encoding="utf-8")
                except Exception:
                    pass
            with _lock:
                _estado.ibge = ibge_real
                _estado.cidade = body.cidade or _estado.cidade
                _estado.uf = body.uf or _estado.uf
            config_store.set_("municipio.ibge", ibge_real)
            if body.cidade:
                config_store.set_("municipio.nome", body.cidade)
            if body.uf:
                config_store.set_("municipio.uf", body.uf)
        return {"ok": True, "aviso": f"Cadastro salvo localmente (servidor indisponível: {e})"}

    _marcar_setup()
    # Grava o IBGE real no disco AGORA — antes de verificar_agora()
    # Sem isso, o próximo check enviaria IBGE vazio e nunca atualizaria o estado
    ibge_real = body.ibge or settings.municipio_ibge
    if ibge_real and len(ibge_real) >= 6:
        try:
            IBGE_CACHE_PATH.write_text(ibge_real, encoding="utf-8")
        except Exception:
            pass
        # Persiste cidade/UF localmente para o /municipio funcionar mesmo antes
        # do servidor retornar os dados atualizados
        if body.cidade:
            try:
                (IBGE_CACHE_PATH.parent / "licenca.cidade").write_text(body.cidade, encoding="utf-8")
            except Exception:
                pass
        # Atualiza o estado em memória para o verificar_agora usar o IBGE correto
        with _lock:
            _estado.ibge = ibge_real
            _estado.cidade = body.cidade or _estado.cidade
            _estado.uf = body.uf or _estado.uf
        # Persiste no config_store para aparecer na tela de Configurações
        config_store.set_("municipio.ibge", ibge_real)
        if body.cidade:
            config_store.set_("municipio.nome", body.cidade)
        if body.uf:
            config_store.set_("municipio.uf", body.uf)
    # Força revalidação com o IBGE correto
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
        _CADASTRO_PENDENTE_PATH.write_text(json.dumps(payload), encoding="utf-8")
    except Exception:
        pass


@router.post("/revalidar")
def revalidar() -> dict:
    """Força uma nova consulta ao servidor administrador.
    Também recupera IBGE do pendente ou do setup se o cache ainda não foi gravado.
    """
    # Recupera IBGE se estado ainda estiver vazio (ex: reinicialização antes do fix)
    with _lock:
        ibge_atual = _estado.ibge
    if not ibge_atual or len(ibge_atual) < 6:
        # Tenta recuperar do arquivo de cadastro pendente
        if _CADASTRO_PENDENTE_PATH.exists():
            try:
                p = json.loads(_CADASTRO_PENDENTE_PATH.read_text(encoding="utf-8"))
                ibge_rec = p.get("ibge", "")
                if ibge_rec and len(ibge_rec) >= 6:
                    IBGE_CACHE_PATH.write_text(ibge_rec, encoding="utf-8")
                    with _lock:
                        _estado.ibge = ibge_rec
                        _estado.cidade = p.get("cidade", _estado.cidade)
            except Exception:
                pass
    _reenviar_cadastro_pendente()
    est = verificar_agora()
    return est.to_dict()


def _tentar_reenvio_pendente() -> None:
    _reenviar_cadastro_pendente()
