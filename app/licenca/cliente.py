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
from app.licenca.public_key import PUBLIC_KEY_PEM as _PUBLIC_KEY_FALLBACK

# --- Configuração via .env ---

# URL fixa do servidor administrador — fallback caso LICENSE_SERVER_URL não esteja no .env.
# Dificulta o uso não autorizado do sistema sem o servidor de licenças.
_SERVIDOR_URL_FIXO = "https://api-mega.linket.com.br"

_url_env = os.getenv("LICENSE_SERVER_URL", "").rstrip("/")
SERVIDOR_URL = _url_env if _url_env else _SERVIDOR_URL_FIXO
INTERVALO_SEGUNDOS = int(os.getenv("LICENSE_CHECK_INTERVAL", str(2 * 60)))
TOLERANCIA_OFFLINE_DIAS = int(os.getenv("LICENSE_OFFLINE_DAYS", "7"))
CACHE_PATH = Path(os.getenv("LICENSE_CACHE_PATH", "./licenca.cache")).resolve()
INSTALL_UUID_PATH = Path(os.getenv("LICENSE_INSTALL_PATH", "./licenca.install")).resolve()
TRIAL_START_PATH = Path(os.getenv("LICENSE_TRIAL_START_PATH", "./licenca.trial")).resolve()
PUBKEY_CACHE_PATH = Path(os.getenv("LICENSE_PUBKEY_PATH", "./licenca.pubkey")).resolve()
IBGE_CACHE_PATH = Path("./licenca.ibge").resolve()  # IBGE persistido aps primeiro check bem-sucedido
TRIAL_DURACAO_DIAS = int(os.getenv("LICENSE_TRIAL_DIAS", "30"))
_SETUP_PATH = Path("./licenca.setup").resolve()  # Sinaliza cadastro inicial enviado

# Sentinel retornado por _carregar_cache() quando o heartbeat expirou (>TOLERANCIA_OFFLINE_DIAS)
_CACHE_HEARTBEAT_EXPIRADO: dict = {"_heartbeat_expirado": True}

# Versão lida do arquivo versao.txt (raiz do projeto) — não usar mais .env para isso
_VERSION_FILE = Path(__file__).resolve().parents[2] / "versao.txt"


def _ler_versao() -> str:
    """Lê a versão atual do arquivo versao.txt. Fallback para '1.0.0'."""
    try:
        return _VERSION_FILE.read_text(encoding="utf-8").strip()
    except Exception:
        return "1.0.0"


VERSAO_CLIENTE = _ler_versao()


# --- Chave pública dinâmica ---

_pubkey_lock = threading.Lock()
_pubkey_pem: str = _PUBLIC_KEY_FALLBACK  # inicia com a hardcoded, atualiza ao conectar


def _carregar_pubkey_cache() -> str | None:
    """Lê a chave pública salva em disco (buscada do servidor anteriormente)."""
    try:
        if PUBKEY_CACHE_PATH.exists():
            return PUBKEY_CACHE_PATH.read_text(encoding="utf-8").strip()
    except Exception:
        pass
    return None


def _salvar_pubkey_cache(pem: str) -> None:
    try:
        PUBKEY_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        PUBKEY_CACHE_PATH.write_text(pem, encoding="utf-8")
    except Exception:
        pass


def _buscar_pubkey_servidor() -> str | None:
    """Busca a chave pública do servidor. Retorna None se indisponível."""
    try:
        req_pk = request.Request(
            f"{SERVIDOR_URL}/api/licenca/public-key",
            headers={"Accept": "application/json"},
        )
        with request.urlopen(req_pk, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        pem = data.get("public_key_pem", "").strip()
        if pem.startswith("-----BEGIN PUBLIC KEY-----"):
            return pem
    except Exception:
        pass
    return None


def _obter_pubkey() -> str:
    """Retorna a chave pública ativa: memória > cache disco > fallback hardcoded."""
    with _pubkey_lock:
        return _pubkey_pem


def _atualizar_pubkey() -> None:
    """Tenta buscar a chave pública do servidor e atualiza memória + disco."""
    global _pubkey_pem
    pem = _buscar_pubkey_servidor()
    if pem:
        with _pubkey_lock:
            _pubkey_pem = pem
        _salvar_pubkey_cache(pem)


# --- Estado global ---

_estado = LicencaEstado()
_lock = threading.Lock()
_ultima_check: datetime | None = None  # Momento da última chamada ao servidor

# Inicializa: tenta carregar do cache de disco (da última execução online)
_cached_pk = _carregar_pubkey_cache()
if _cached_pk:
    _pubkey_pem = _cached_pk

# Carrega IBGE persistido (para usar no primeiro check após reinicialização)
try:
    if IBGE_CACHE_PATH.exists():
        _ibge_persistido = IBGE_CACHE_PATH.read_text(encoding="utf-8").strip()
        if len(_ibge_persistido) >= 6:
            _estado.ibge = _ibge_persistido
except Exception:
    pass

# Detecção de adulteração: se o setup foi concluído mas o cache de licença foi removido
# (sinal de que alguém tentou apagar a licença para resetar o sistema)
if _SETUP_PATH.exists() and not CACHE_PATH.exists():
    with _lock:
        _estado.valido = False
        _estado.status = "adulterado"
        _estado.motivo = (
            "Arquivo de licença ausente ou removido. "
            "Possível adulteração detectada. Contate o suporte."
        )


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
        pub = serialization.load_pem_public_key(_obter_pubkey().encode("utf-8"))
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
            return _CACHE_HEARTBEAT_EXPIRADO  # Bloqueia — não cai em trial_local
        payload = _verificar_assinatura(
            d["resposta"]["payload_b64"],
            d["resposta"]["assinatura_b64"],
        )
        return payload
    except Exception:
        return None


def _registrar_check() -> None:
    global _ultima_check
    _ultima_check = datetime.now(timezone.utc)


def segundos_desde_ultimo_check() -> float:
    """Quantos segundos se passaram desde a última verificação com o servidor."""
    if _ultima_check is None:
        return float("inf")
    return (datetime.now(timezone.utc) - _ultima_check).total_seconds()


def _aplicar_payload(payload: dict[str, Any], origem: str) -> None:
    _registrar_check()
    ibge = payload.get("ibge", "") or ""
    # Se o servidor retornou IBGE vazio mas temos um salvo localmente, preserva
    if not ibge or len(ibge) < 6:
        try:
            if IBGE_CACHE_PATH.exists():
                ibge_local = IBGE_CACHE_PATH.read_text(encoding="utf-8").strip()
                if len(ibge_local) >= 6:
                    ibge = ibge_local
        except Exception:
            pass
    with _lock:
        _estado.ibge = ibge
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
        # Dados de contato vindos do servidor administrador
        _estado.contato_email = payload.get("contato_email", "") or ""
        _estado.contato_whatsapp = payload.get("contato_whatsapp", "") or ""
        _estado.contato_logo_url = payload.get("contato_logo_url", "") or ""
        _estado.contato_nome_sistema = payload.get("contato_nome_sistema", "Mega APS") or "Mega APS"
        _estado.contato_mensagem = payload.get("contato_mensagem", "") or ""
        # Dados de atualização vindos do servidor administrador
        _estado.versao_disponivel = payload.get("versao_disponivel", "") or ""
        _estado.url_download = payload.get("url_download", "") or ""
    # Persiste IBGE em disco se válido (para usar nos próximos checks após reinicialização)
    if ibge and len(ibge) >= 6:
        try:
            IBGE_CACHE_PATH.write_text(ibge, encoding="utf-8")
        except Exception:
            pass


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
    _registrar_check()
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
    """Sempre True pois há URL fixa hardcoded como fallback.
    Retorna False apenas se a URL final contiver placeholder de exemplo."""
    if not SERVIDOR_URL:
        return False
    placeholders = ("seudominio.com.br", "example.com")
    return not any(p in SERVIDOR_URL for p in placeholders)


def verificar_agora() -> LicencaEstado:
    """Chama o servidor administrador e atualiza o estado.

    Fluxo em cascata:
     1. Setup ainda não feito → trial local silencioso (não cria registro no admin)
     2. Servidor configurado e acessível → usa licença retornada
     3. Servidor inacessível + cache válido → usa cache
     4. Servidor inacessível + sem cache + cadastro pendente → bloqueia (offline_bloqueado)
     4. Servidor inacessível + sem cache + sem cadastro → trial local temporário
     5. Trial local expirado → estado inválido (middleware bloqueia)
     6. URL não configurada → trial local direto
    """
    if not _url_configurada():
        _aplicar_trial_local()
        return estado_atual()

    # Antes do primeiro acesso: usa IBGE do cache/estado se disponível,
    # caso contrário usa trial local sem enviar para o servidor
    ibge = settings.municipio_ibge
    # Se já temos um estado com IBGE real (vindo do servidor anteriormente), usa ele
    with _lock:
        ibge_estado = _estado.ibge
    if ibge_estado and len(ibge_estado) >= 6:
        ibge = ibge_estado

    body = json.dumps({
        "ibge": ibge,
        "install_uuid": _get_install_uuid(),
        "versao": VERSAO_CLIENTE,
        "cidade": settings.municipio_nome,
        "uf": "",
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
        # Atualiza a chave pública em memória/disco (rotação automática)
        _atualizar_pubkey()
        payload = _verificar_assinatura(data["payload_b64"], data["assinatura_b64"])
        if not payload:
            raise ValueError("Assinatura inválida")
        # Servidor respondeu com sucesso → salva cache e usa resposta
        _salvar_cache(data)
        _aplicar_payload(payload, "servidor")
        # Limpa trial local pois licença vem do servidor
        try:
            TRIAL_START_PATH.unlink(missing_ok=True)
        except Exception:
            pass
        # Aproveita que o servidor está online para reenviar cadastro pendente
        _reenviar_cadastro_pendente()

    except (error.URLError, TimeoutError, ValueError, KeyError) as e:
        # Servidor inacessível ou resposta inválida
        cached = _carregar_cache()
        if cached is _CACHE_HEARTBEAT_EXPIRADO:
            # Heartbeat expirado: bloqueia completamente (não há trial_local como fuga)
            with _lock:
                _estado.valido = False
                _estado.status = "offline_bloqueado"
                _estado.motivo = (
                    f"Validação offline expirada após {TOLERANCIA_OFFLINE_DIAS} dias sem conexão. "
                    "Conecte o sistema à internet para continuar."
                )
                _estado.erro_comunicacao = str(e)[:100]
                _estado.ultima_verificacao = datetime.now(timezone.utc).isoformat() + " (heartbeat-expirado)"
        elif cached:
            _aplicar_payload(cached, "cache")
            with _lock:
                _estado.erro_comunicacao = f"offline — usando cache ({str(e)[:80]})"
        else:
            # Sem cache e sem servidor
            if _SETUP_PATH.exists():
                # Cadastro já foi enviado: NÃO permite trial_local como fuga.
                # Bloqueia até a conexão ser restabelecida.
                with _lock:
                    _estado.valido = False
                    _estado.status = "offline_bloqueado"
                    _estado.motivo = (
                        "Não foi possível conectar ao servidor de licenças e não há cache válido. "
                        "Conecte o sistema à internet para continuar."
                    )
                    _estado.erro_comunicacao = str(e)[:100]
                    _estado.ultima_verificacao = datetime.now(timezone.utc).isoformat() + " (sem-cache)"
            else:
                # Cadastro ainda não realizado: permite trial local temporário
                # (usuário ainda está na tela de primeiro acesso)
                _aplicar_trial_local()
                with _lock:
                    _estado.erro_comunicacao = f"servidor inacessível — {str(e)[:100]}"

    return estado_atual()


# --- Reenvio de cadastro pendente ---

_CADASTRO_PENDENTE_PATH = Path("./licenca.cadastro_pendente").resolve()


def _reenviar_cadastro_pendente() -> None:
    """Se existe um cadastro salvo localmente (enviado quando admin estava fora),
    tenta reenviar agora que o servidor está acessível. Remove o arquivo em caso
    de sucesso ou erro permanente (4xx)."""
    if not _CADASTRO_PENDENTE_PATH.exists():
        return
    try:
        payload = json.loads(_CADASTRO_PENDENTE_PATH.read_text(encoding="utf-8"))
        req = request.Request(
            f"{SERVIDOR_URL}/api/licenca/cadastro",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with request.urlopen(req, timeout=10) as resp:
            resp.read()
        _CADASTRO_PENDENTE_PATH.unlink(missing_ok=True)
    except error.HTTPError as e:
        if e.code and 400 <= e.code < 500:
            # Erro permanente (ex: 422 dados inválidos) — descarta para não ficar em loop
            _CADASTRO_PENDENTE_PATH.unlink(missing_ok=True)
    except Exception:
        pass  # servidor ainda indisponível — tenta na próxima rodada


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
