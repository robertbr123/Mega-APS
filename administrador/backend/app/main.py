"""Mega APS — Servidor Administrador (emissão e validação de licenças)."""
from __future__ import annotations
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field

from app import config, crypto, db
from app.auth import (
    admin_atual, autenticar_admin, criar_token,
)


app = FastAPI(title="Mega APS — Administrador", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup() -> None:
    db.init_db()
    crypto.init_keys()


# =========================================================================
# PAYLOADS
# =========================================================================

class LoginResp(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LicencaIn(BaseModel):
    ibge: str = Field(min_length=6, max_length=10)
    cidade: str
    uf: str | None = None
    cliente_nome: str
    email_contato: str | None = None
    telefone: str | None = None
    status: str = "ativa"              # ativa | suspensa
    trial: bool = False
    expira_em: str                     # YYYY-MM-DD
    modulos: list[str] = []
    observacoes: str | None = None
    nome_secretario: str | None = None
    responsavel_instalacao: str | None = None


class LicencaUpdate(BaseModel):
    cidade: str | None = None
    uf: str | None = None
    cliente_nome: str | None = None
    email_contato: str | None = None
    telefone: str | None = None
    status: str | None = None
    trial: bool | None = None
    expira_em: str | None = None
    modulos: list[str] | None = None
    observacoes: str | None = None
    nome_secretario: str | None = None
    responsavel_instalacao: str | None = None


class CheckIn(BaseModel):
    ibge: str
    install_uuid: str | None = None
    versao: str | None = None
    cidade: str | None = None
    uf: str | None = None


class CadastroIn(BaseModel):
    ibge: str
    install_uuid: str | None = None
    versao: str | None = None
    cidade: str | None = None
    cliente_nome: str | None = None
    email_contato: str | None = None
    telefone: str | None = None
    nome_secretario: str | None = None
    responsavel_instalacao: str | None = None


# =========================================================================
# ROTAS PÚBLICAS (chamadas pelo Mega APS instalado no cliente)
# =========================================================================

@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "servico": "mega-aps-administrador"}


@app.get("/api/licenca/public-key")
def public_key() -> dict:
    """Chave pública para o cliente validar assinaturas."""
    return {"public_key_pem": crypto.public_key_pem()}


@app.post("/api/licenca/cadastro")
def cadastro_municipio(body: CadastroIn, request: Request) -> dict:
    """Recebe dados de cadastro do município no primeiro acesso.
    Atualiza ou cria a licença trial com as informações do município.
    Se já existia um trial pelo install_uuid (criado antes do primeiro acesso
    com IBGE desconhecido), migra ele para o IBGE real em vez de criar duplicata.
    """
    ip = request.client.host if request.client else None
    cidade = body.cidade or f"Município {body.ibge}"

    # 1. Já existe licença com o IBGE correto?
    lic = db.get_by_ibge(body.ibge)

    if not lic and body.install_uuid:
        # 2. Existe trial anterior pelo install_uuid (IBGE era desconhecido)?
        lic_antiga = db.get_by_install_uuid(body.install_uuid)
        if lic_antiga and lic_antiga.get("trial"):
            # Migra o IBGE/cidade do trial existente
            migrado = db.migrar_trial_para_ibge(lic_antiga["id"], body.ibge, cidade, None)
            lic = migrado or lic_antiga

    if not lic:
        # 3. Nenhuma licença encontrada: cria trial novo
        lic = db.criar_trial(
            ibge=body.ibge,
            cidade=cidade,
            uf=None,
            install_uuid=body.install_uuid,
        )

    # Atualiza campos de contato enviados pelo município
    campos: dict = {}
    if body.cidade:
        campos["cidade"] = body.cidade
    if body.cliente_nome:
        campos["cliente_nome"] = body.cliente_nome
    if body.email_contato:
        campos["email_contato"] = body.email_contato
    if body.telefone:
        campos["telefone"] = body.telefone
    if body.nome_secretario:
        campos["nome_secretario"] = body.nome_secretario
    if body.responsavel_instalacao:
        campos["responsavel_instalacao"] = body.responsavel_instalacao

    if campos:
        db.update_licenca(lic["id"], **campos)

    db.registrar_check(body.ibge, body.install_uuid, body.versao, ip, "cadastro")
    return {"ok": True}


@app.post("/api/licenca/check")
def check_licenca(body: CheckIn, request: Request) -> dict:
    """Valida licença do município. Se IBGE não existe, cria trial automático.
    IBGE vazio ou com menos de 6 dígitos retorna trial temporário sem salvar.
    """
    ip = request.client.host if request.client else None

    # IBGE inválido (antes do primeiro acesso): retorna trial temporário sem persistir
    ibge_valido = body.ibge and len(body.ibge.strip()) >= 6
    if not ibge_valido:
        from datetime import timedelta
        expira = (datetime.now(timezone.utc) + timedelta(days=30)).date().isoformat()
        payload_tmp = {
            "ibge": body.ibge or "",
            "cidade": body.cidade or "Aguardando cadastro",
            "uf": body.uf,
            "cliente": "Trial — Cadastro pendente",
            "valido": True,
            "status": "trial",
            "trial": True,
            "expira_em": expira,
            "modulos": ["isf", "qualidade", "bpa"],
            "motivo": "Primeiro acesso ainda não realizado",
        }
        return crypto.assinar_payload(payload_tmp)

    lic = db.get_by_ibge(body.ibge)

    if not lic:
        # Primeira vez desse IBGE: cria trial (aguardando aprovação)
        lic = db.criar_trial(
            ibge=body.ibge,
            cidade=body.cidade or f"Município {body.ibge}",
            uf=body.uf,
            install_uuid=body.install_uuid,
        )
        db.registrar_check(body.ibge, body.install_uuid, body.versao, ip, "trial_criado")
    else:
        db.incrementar_check(body.ibge, body.install_uuid, body.versao)

    # Aguardando aprovação manual: bloqueado até um admin aprovar no painel
    if lic["status"] == "aguardando_aprovacao":
        cfg = db.get_config()
        db.registrar_check(body.ibge, body.install_uuid, body.versao, ip, "aguardando_aprovacao")
        payload_ag = {
            "ibge": lic["ibge"],
            "cidade": lic["cidade"],
            "uf": lic.get("uf"),
            "cliente": lic["cliente_nome"],
            "valido": False,
            "status": "aguardando_aprovacao",
            "trial": True,
            "expira_em": lic["expira_em"],
            "modulos": [],
            "motivo": "Cadastro recebido. Aguardando aprovação da equipe Mega APS.",
            "emitida_em": datetime.now(timezone.utc).isoformat(),
            "contato_email": cfg["email_contato"],
            "contato_whatsapp": cfg["whatsapp"],
            "contato_logo_url": cfg["logo_url"],
            "contato_nome_sistema": cfg["nome_sistema"],
            "contato_mensagem": "",
            "versao_disponivel": cfg["versao_disponivel"],
            "url_download": cfg["url_download"],
        }
        return crypto.assinar_payload(payload_ag)

    hoje = datetime.now(timezone.utc).date().isoformat()
    expirada = lic["expira_em"] < hoje
    suspensa = lic["status"] != "ativa"
    valido = not (expirada or suspensa)

    # Trial esgotado: licença trial que expirou ou foi suspensa (muícipípio não pode reinstalar
    # e ganhar novo trial — precisa contratar)
    trial_esgotado = lic["trial"] and not valido
    if trial_esgotado:
        status_payload = "trial_esgotado"
    elif suspensa:
        status_payload = "suspensa"
    elif expirada:
        status_payload = "expirada"
    else:
        status_payload = lic["status"]

    if trial_esgotado:
        motivo = "Período de avaliação gratuita já utilizado"
    elif suspensa:
        motivo = "Licença suspensa"
    elif expirada:
        motivo = "Licença expirada"
    else:
        motivo = ""

    resultado = "valida" if valido else ("trial_esgotado" if trial_esgotado else ("suspensa" if suspensa else "expirada"))
    db.registrar_check(body.ibge, body.install_uuid, body.versao, ip, resultado)

    # Inclui dados de contato no payload para o cliente exibir na tela de bloqueio
    cfg = db.get_config()

    # Monta payload assinado
    payload = {
        "ibge": lic["ibge"],
        "cidade": lic["cidade"],
        "uf": lic.get("uf"),
        "cliente": lic["cliente_nome"],
        "valido": valido,
        "status": status_payload,
        "trial": lic["trial"],
        "expira_em": lic["expira_em"],
        "modulos": lic["modulos"],
        "motivo": motivo,
        "emitida_em": datetime.now(timezone.utc).isoformat(),
        "proximo_check_em": 24 * 3600,
        "contato_email": cfg["email_contato"],
        "contato_whatsapp": cfg["whatsapp"],
        "contato_logo_url": cfg["logo_url"],
        "contato_nome_sistema": cfg["nome_sistema"],
        "contato_mensagem": cfg["mensagem_trial_esgotado"] if trial_esgotado else "",
        # Atualização disponível — enviado para todos os clientes
        "versao_disponivel": cfg["versao_disponivel"],
        "url_download": cfg["url_download"],
    }
    return crypto.assinar_payload(payload)


# =========================================================================
# AUTENTICAÇÃO ADMIN
# =========================================================================

@app.post("/api/admin/login", response_model=LoginResp)
def login(form: OAuth2PasswordRequestForm = Depends()) -> dict:
    if not autenticar_admin(form.username, form.password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Credenciais inválidas")
    return {"access_token": criar_token(form.username), "token_type": "bearer"}


@app.get("/api/admin/me")
def me(admin: dict = Depends(admin_atual)) -> dict:
    return admin


# =========================================================================
# CRUD DE LICENÇAS (admin)
# =========================================================================

@app.get("/api/admin/licencas")
def listar(
    status: str | None = None,
    busca: str | None = None,
    trial: bool | None = None,
    _: dict = Depends(admin_atual),
) -> list[dict]:
    return db.list_licencas(status=status, busca=busca, trial=trial)


@app.get("/api/admin/licencas/{lid}")
def obter(lid: int, _: dict = Depends(admin_atual)) -> dict:
    lic = db.get_by_id(lid)
    if not lic:
        raise HTTPException(404, "Licença não encontrada")
    return lic


@app.post("/api/admin/licencas", status_code=201)
def criar(body: LicencaIn, _: dict = Depends(admin_atual)) -> dict:
    if db.get_by_ibge(body.ibge):
        raise HTTPException(409, f"Já existe licença para o IBGE {body.ibge}")
    return db.create_licenca(body.model_dump())


@app.patch("/api/admin/licencas/{lid}")
def editar(lid: int, body: LicencaUpdate, _: dict = Depends(admin_atual)) -> dict:
    if not db.get_by_id(lid):
        raise HTTPException(404, "Licença não encontrada")
    return db.update_licenca(lid, **body.model_dump(exclude_unset=True))


@app.delete("/api/admin/licencas/{lid}")
def excluir(lid: int, _: dict = Depends(admin_atual)) -> dict:
    if not db.get_by_id(lid):
        raise HTTPException(404, "Licença não encontrada")
    db.delete_licenca(lid)
    return {"ok": True}


@app.post("/api/admin/licencas/{lid}/suspender")
def suspender(lid: int, _: dict = Depends(admin_atual)) -> dict:
    """Suspende imediatamente a licença. Na próxima verificação do cliente
    (até 24h, ou forçando reinício) o sistema bloqueia."""
    if not db.get_by_id(lid):
        raise HTTPException(404, "Licença não encontrada")
    return db.update_licenca(lid, status="suspensa")


@app.post("/api/admin/licencas/{lid}/reativar")
def reativar(lid: int, _: dict = Depends(admin_atual)) -> dict:
    """Reativa uma licença suspensa."""
    if not db.get_by_id(lid):
        raise HTTPException(404, "Licença não encontrada")
    return db.update_licenca(lid, status="ativa")


@app.post("/api/admin/licencas/{lid}/aprovar")
def aprovar(lid: int, _: dict = Depends(admin_atual)) -> dict:
    """Aprova um trial em aguardando_aprovacao, liberando o acesso ao cliente."""
    lic = db.get_by_id(lid)
    if not lic:
        raise HTTPException(404, "Licença não encontrada")
    if lic["status"] != "aguardando_aprovacao":
        raise HTTPException(409, "Licença não está aguardando aprovação")
    updated = db.aprovar_trial(lid)
    db.registrar_check(lic["ibge"], None, None, None, "aprovado_manual")
    return updated


@app.get("/api/admin/metricas")
def metricas(_: dict = Depends(admin_atual)) -> dict:
    return db.metricas()


# =========================================================================
# CONFIGURAÇÕES DO SISTEMA (admin)
# =========================================================================

class ConfigIn(BaseModel):
    email_contato: str | None = None
    whatsapp: str | None = None
    logo_url: str | None = None
    nome_sistema: str | None = None
    mensagem_trial_esgotado: str | None = None
    versao_disponivel: str | None = None   # ex: "1.2.0" — vazio remove aviso
    url_download: str | None = None        # URL do ZIP da nova versão


@app.get("/api/config")
def config_publico() -> dict:
    """Retorna configurações públicas (sem auth) — usadas pelo Mega APS cliente."""
    cfg = db.get_config()
    return {
        "email_contato": cfg["email_contato"],
        "whatsapp": cfg["whatsapp"],
        "logo_url": cfg["logo_url"],
        "nome_sistema": cfg["nome_sistema"],
        "mensagem_trial_esgotado": cfg["mensagem_trial_esgotado"],
    }


@app.get("/api/admin/config")
def config_obter(_: dict = Depends(admin_atual)) -> dict:
    return db.get_config()


@app.put("/api/admin/config")
def config_salvar(body: ConfigIn, _: dict = Depends(admin_atual)) -> dict:
    dados = body.model_dump(exclude_none=True)
    return db.set_config(dados)
