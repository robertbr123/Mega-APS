"""Cliente HTTP do servidor administrador. Verifica assinatura RSA, mantém
cache local (7 dias tolerância offline) e agenda revalidação periódica."""
from __future__ import annotations
import base64
import json
import os
import threading
import time
import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib import error, request

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

from app.config import settings
from app.licenca.estado import LicencaEstado
from app.licenca.public_key import PUBLIC_KEY_PEM

# --- Configuração via .env ---

SERVIDOR_URL = os.getenv("LICENSE_SERVER_URL", "").rstrip("/")
INTERVALO_SEGUNDOS = int(os.getenv("LICENSE_CHECK_INTERVAL", str(24 * 3600)))
TOLERANCIA_OFFLINE_DIAS = int(os.getenv("LICENSE_OFFLINE_DAYS", "7"))
CACHE_PATH = Path(os.getenv("LICENSE_CACHE_PATH", "./licenca.cache")).resolve()
INSTALL_UUID_PATH = Path(os.getenv("LICENSE_INSTALL_PATH", "./licenca.install")).resolve()
TRIAL_START_PATH = Path(os.getenv("LICENSE_TRIAL_START_PATH", "./licenca.trial")).resolve()
TRIAL_DURACAO_DIAS = int(os.getenv("LICENSE_TRIAL_DIAS", "30"))
VERSAO_CLIENTE = os.getenv("MEGA_APS_VERSAO", "1.0.0")


# --- Estado global ---

_estado = LicencaEstado()
_lock = threading.Lock()


def estado_atual() -> LicencaEstado:
    with _lock:
        return _estado


# --- Helpers ---

def _get_install_uuid() -> str:
    try:
        if INSTALL_UUID_PATH.exists():
            return INSTALL_UUID_PATH.read_text(encoding="utf-8").strip()
    except Exception:
        pass
    try:
        INSTALL_UUID_PATH.parent.mkdir(parents=True, exist_ok=True)
        novo = str(uuid.uuid4())
        INSTALL_UUID_PATH.write_text(novo, encoding="utf-8")
        return novo
    except Exception:
        return str(uuid.uuid4())


def _verificar_assinatura(payload_b64: str, assinatura_b64: str) -> dict | None:
    try:
        pub = serialization.load_pem_public_key(PUBLIC_KEY_PEM.encode("utf-8"))
        payload_bytes = base64.b64decode(payload_b64)
        assinatura = base64.b64decode(assinatura_b64)
        pub.verify(  # type: ignore[attr-defined]
            assinatura,
            payload_bytes,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
            hashes.SHA256(),
        )
        return json.loads(payload_bytes.decode("utf-8"))
    except (InvalidSignature, ValueError, Exception):
        return None


def _salvar_cache(resposta_assinada: dict) -> None:
    try:
        CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        CACHE_PATH.write_text(json.dumps({
            "salvo_em": datetime.now(timezone.utc).isoformat(),
            "resposta": resposta_assinada,
        }), encoding="utf-8")
    except Exception:
        pass


def _carregar_cache() -> dict | None:
    try:
        if not CACHE_PATH.exists():
            return None
        d = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
        # Verifica idade
        salvo = datetime.fromisoformat(d["salvo_em"])
        idade_dias = (datetime.now(timezone.utc) - salvo).days
        if idade_dias > TOLERANCIA_OFFLINE_DIAS:
            return None
        payload = _verificar_assinatura(
            d["resposta"]["payload_b64"],
            d["resposta"]["assinatura_b64"],
        )
        return payload
    except Exception:
        return None


def _aplicar_payload(payload: dict[str, Any], origem: str) -> None:
    with _lock:
        _estado.ibge = payload.get("ibge", "")
        _estado.cidade = payload.get("cidade", "")
        _estado.uf = payload.get("uf") or ""
        _estado.cliente = payload.get("cliente", "")
        _estado.valido = bool(payload.get("valido", False))
        _estado.status = payload.get("status", "desconhecido")
        _estado.trial = bool(payload.get("trial", False))
        _estado.expira_em = payload.get("expira_em", "")
        _estado.modulos = payload.get("modulos") or []
        _estado.motivo = payload.get("motivo", "")
        _estado.erro_comunicacao = ""
        _estado.ultima_verificacao = f"{datetime.now(timezone.utc).isoformat()} ({origem})"


# --- Chamada HTTP ---

def _trial_inicio() -> date:
    """Retorna a data em que o trial local foi iniciado.
    Grava no disco na primeira vez — persistente entre boots."""
    try:
        if TRIAL_START_PATH.exists():
            return date.fromisoformat(TRIAL_START_PATH.read_text(encoding="utf-8").strip())
    except Exception:
        pass
    hoje = date.today()
    try:
        TRIAL_START_PATH.parent.mkdir(parents=True, exist_ok=True)
        TRIAL_START_PATH.write_text(hoje.isoformat(), encoding="utf-8")
    except Exception:
        pass
    return hoje


def _aplicar_trial_local() -> None:
    """Modo trial local — quando servidor de licenças não está configurado
    ou inacessível na primeira execução.

    Conta a partir da data de início persistida em disco. Ao expirar o prazo,
    o estado fica inválido e o middleware bloqueia o sistema.
    """
    inicio = _trial_inicio()
    # Trial de N dias = N dias de uso inclusive hoje. Se começou em 19/04
    # com N=30, o último dia válido é 18/05 (= inicio + 29).
    expira = inicio + timedelta(days=TRIAL_DURACAO_DIAS - 1)
    hoje = date.today()
    valido = hoje <= expira
    dia_atual = (hoje - inicio).days + 1           # dia 1 no primeiro uso
    motivo = (
        f"Trial local dia {dia_atual} de {TRIAL_DURACAO_DIAS} — "
        f"iniciado em {inicio.strftime('%d/%m/%Y')}, expira em {expira.strftime('%d/%m/%Y')}"
    )
    if not valido:
        motivo = f"Trial local expirou em {expira.strftime('%d/%m/%Y')}. Configure LICENSE_SERVER_URL."
    with _lock:
        _estado.ibge = settings.municipio_ibge
        _estado.cidade = settings.municipio_nome
        _estado.uf = ""
        _estado.cliente = f"Trial Local — {settings.municipio_nome}"
        _estado.valido = valido
        _estado.status = "trial_local" if valido else "trial_expirado"
        _estado.trial = True
        _estado.expira_em = expira.isoformat()
        _estado.modulos = ["*"]
        _estado.motivo = motivo
        _estado.erro_comunicacao = ""
        _estado.ultima_verificacao = f"{datetime.now(timezone.utc).isoformat()} (trial-local)"


def _url_configurada() -> bool:
    """Retorna False quando a URL está vazia ou é o placeholder do .env.example."""
    if not SERVIDOR_URL:
        return False
    placeholders = ("seudominio.com.br", "example.com", "localhost")
    return not any(p in SERVIDOR_URL for p in placeholders)


def verificar_agora() -> LicencaEstado:
    """Chama o servidor administrador e atualiza o estado.

    Fallbacks em cascata:
     1. URL não configurada (vazia/placeholder) → trial local
     2. Servidor acessível → valida resposta assinada
     3. Servidor inacessível + cache válido → usa cache
     4. Servidor inacessível + sem cache → trial local (primeira vez)
    """
    if not _url_configurada():
        _aplicar_trial_local()
        return estado_atual()

    body = json.dumps({
        "ibge": settings.municipio_ibge,
        "install_uuid": _get_install_uuid(),
        "versao": VERSAO_CLIENTE,
        "cidade": settings.municipio_nome,
        "uf": "",  # opcional — servidor aceita sem UF
    }).encode("utf-8")

    req = request.Request(
        f"{SERVIDOR_URL}/api/licenca/check",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        payload = _verificar_assinatura(data["payload_b64"], data["assinatura_b64"])
        if not payload:
            raise ValueError("Assinatura inválida")
        _salvar_cache(data)
        _aplicar_payload(payload, "servidor")
    except (error.URLError, TimeoutError, ValueError, KeyError) as e:
        # Tenta cache
        cached = _carregar_cache()
        if cached:
            _aplicar_payload(cached, "cache")
            with _lock:
                _estado.erro_comunicacao = f"offline — usando cache ({str(e)[:80]})"
        else:
            # Sem cache e sem conexão → primeira execução em modo offline.
            # Aplica trial local mas mantém aviso visível.
            _aplicar_trial_local()
            with _lock:
                _estado.erro_comunicacao = f"servidor inacessível — {str(e)[:100]}"

    return estado_atual()


# --- Loop de verificação periódica ---

_thread: threading.Thread | None = None


def iniciar_verificacao_periodica() -> None:
    """Inicia verificação no boot e depois de INTERVALO_SEGUNDOS em loop.
    Chamado no startup da app."""
    global _thread
    if _thread and _thread.is_alive():
        return
    verificar_agora()

    def _loop():
        while True:
            time.sleep(INTERVALO_SEGUNDOS)
            try:
                verificar_agora()
            except Exception:
                pass

    _thread = threading.Thread(target=_loop, daemon=True, name="licenca-watcher")
    _thread.start()
