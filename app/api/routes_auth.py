"""Endpoints de autenticação e gestão de usuários."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field

from app.auth import users_db
from app.auth.security import hash_password, verify_password, create_token
from app.auth.deps import current_user, require_admin
from app.auth.permissions import listar_perfis, listar_permissoes

router = APIRouter(prefix="/auth", tags=["auth"])


class UserOut(BaseModel):
    id: int
    username: str
    full_name: str
    email: str | None = None
    role: str
    cbo: str | None = None
    cns: str | None = None
    equipe_ine: str | None = None
    cnes: str | None = None
    microarea: str | None = None
    ativo: int = 1
    onboarded: int = 0
    criado_em: str | None = None
    ultimo_login: str | None = None


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    full_name: str = Field(min_length=3, max_length=120)
    password: str = Field(min_length=6, max_length=128)
    role: str
    email: str | None = None
    cbo: str | None = None
    cns: str | None = None
    equipe_ine: str | None = None
    cnes: str | None = None
    microarea: str | None = None


class UserUpdate(BaseModel):
    full_name: str | None = None
    email: str | None = None
    role: str | None = None
    cbo: str | None = None
    cns: str | None = None
    equipe_ine: str | None = None
    cnes: str | None = None
    microarea: str | None = None
    ativo: int | None = None


class PasswordChange(BaseModel):
    atual: str
    nova: str = Field(min_length=6)


@router.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()) -> dict:
    user = users_db.get_user(form.username)
    if not user or not verify_password(form.password, user["password_hash"]):
        users_db.audit(form.username, None, "login_falho", "senha incorreta ou usuário inexistente")
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Usuário ou senha inválidos")
    token = create_token(user["username"], user["role"], {"uid": user["id"]})
    users_db.touch_login(user["username"])
    users_db.audit(user["username"], user["role"], "login")
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {k: v for k, v in user.items() if k != "password_hash"},
    }


@router.get("/me", response_model=UserOut)
def me(user: dict = Depends(current_user)) -> dict:
    return user


@router.post("/me/password")
def change_my_password(body: PasswordChange, user: dict = Depends(current_user)) -> dict:
    full = users_db.get_user(user["username"])
    if not full or not verify_password(body.atual, full["password_hash"]):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Senha atual incorreta")
    users_db.update_user(user["id"], password_hash=hash_password(body.nova))
    users_db.audit(user["username"], user["role"], "change_password")
    return {"ok": True}


# --- Gestão de usuários (apenas admin) ---

@router.get("/tem-usuarios")
def tem_usuarios() -> dict:
    """Verifica se já existe algum usuário cadastrado (usado no fluxo de primeiro acesso)."""
    return {"tem_usuarios": users_db.count_users() > 0}


@router.post("/primeiro-usuario", response_model=UserOut, status_code=201)
def criar_primeiro_usuario(body: UserCreate) -> dict:
    """Cria o primeiro usuário admin sem exigir autenticação.
    Falha com 409 se já existir qualquer usuário cadastrado.
    """
    if users_db.count_users() > 0:
        raise HTTPException(status.HTTP_409_CONFLICT, "Já existem usuários cadastrados")
    uid = users_db.create_user(
        body.username, body.full_name, hash_password(body.password), "admin",
        email=body.email,
    )
    users_db.audit(body.username, "admin", "create_user", f"uid={uid} primeiro_usuario=true")
    return users_db.get_user_by_id(uid)


@router.get("/users", response_model=list[UserOut])
def list_users(_: dict = Depends(require_admin)) -> list[dict]:
    return users_db.list_users()


@router.post("/users", response_model=UserOut)
def create_user(body: UserCreate, admin: dict = Depends(require_admin)) -> dict:
    if users_db.get_user(body.username):
        raise HTTPException(status.HTTP_409_CONFLICT, "Usuário já existe")
    if body.role not in {"admin", "gestor", "medico", "enfermeiro", "odonto", "tecnico", "acs"}:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Role inválida")
    uid = users_db.create_user(
        body.username, body.full_name, hash_password(body.password), body.role,
        email=body.email, cbo=body.cbo, cns=body.cns,
        equipe_ine=body.equipe_ine, cnes=body.cnes, microarea=body.microarea,
    )
    users_db.audit(admin["username"], admin["role"], "create_user", f"uid={uid} username={body.username}")
    return users_db.get_user_by_id(uid)


@router.patch("/users/{uid}", response_model=UserOut)
def update_user(uid: int, body: UserUpdate, admin: dict = Depends(require_admin)) -> dict:
    if not users_db.get_user_by_id(uid):
        raise HTTPException(404, "Usuário não encontrado")
    fields = {k: v for k, v in body.model_dump().items() if v is not None}
    users_db.update_user(uid, **fields)
    users_db.audit(admin["username"], admin["role"], "update_user", f"uid={uid} {fields}")
    return users_db.get_user_by_id(uid)


@router.post("/users/{uid}/reset-password")
def reset_password(uid: int, body: dict, admin: dict = Depends(require_admin)) -> dict:
    nova = body.get("nova", "")
    if len(nova) < 6:
        raise HTTPException(400, "Senha deve ter ao menos 6 caracteres")
    if not users_db.get_user_by_id(uid):
        raise HTTPException(404, "Usuário não encontrado")
    users_db.update_user(uid, password_hash=hash_password(nova))
    users_db.audit(admin["username"], admin["role"], "reset_password", f"uid={uid}")
    return {"ok": True}


@router.delete("/users/{uid}")
def delete_user(uid: int, admin: dict = Depends(require_admin)) -> dict:
    alvo = users_db.get_user_by_id(uid)
    if not alvo:
        raise HTTPException(404, "Usuário não encontrado")
    if alvo["id"] == admin["id"]:
        raise HTTPException(400, "Você não pode excluir o seu próprio usuário")
    # Impede excluir o último admin
    if alvo["role"] == "admin":
        todos_admins = [u for u in users_db.list_users() if u["role"] == "admin" and u["ativo"]]
        if len(todos_admins) <= 1:
            raise HTTPException(400, "Não é possível excluir o último administrador ativo")
    users_db.delete_user(uid)
    users_db.audit(admin["username"], admin["role"], "delete_user",
                   f"uid={uid} username={alvo['username']}")
    return {"ok": True}


@router.get("/audit")
def audit(limite: int = 200, _: dict = Depends(require_admin)) -> list[dict]:
    return users_db.audit_log(limite)


# --- Perfis e permissões (admin) ---

class PermissoesUpdate(BaseModel):
    codigos_enabled: dict[str, bool]  # {"pacientes.buscar": true, "bpa.view": false}


@router.get("/perfis")
def perfis(_: dict = Depends(require_admin)) -> dict:
    """Retorna os 7 perfis do sistema com suas permissões e descrições."""
    return {
        "perfis": listar_perfis(),
        "permissoes": listar_permissoes(),
        "usuarios_por_perfil": users_db.count_by_role(),
    }


@router.put("/perfis/{role}/permissoes")
def atualizar_permissoes(role: str, body: PermissoesUpdate, admin: dict = Depends(require_admin)) -> dict:
    if role not in {"admin", "gestor", "medico", "enfermeiro", "odonto", "tecnico", "acs"}:
        raise HTTPException(400, f"Role inválido: {role}")
    # Trava: admin deve manter permissões core
    if role == "admin":
        criticas = {"usuarios.listar", "usuarios.criar", "perfis.view"}
        if any(not body.codigos_enabled.get(c, True) for c in criticas):
            raise HTTPException(400, "Não é possível remover permissões críticas do administrador")
    users_db.set_role_permissions(role, body.codigos_enabled)
    users_db.audit(admin["username"], admin["role"], "update_permissoes",
                   f"role={role} {sum(body.codigos_enabled.values())}/{len(body.codigos_enabled)} liberadas")
    return {"ok": True, "role": role}


@router.post("/perfis/{role}/reset")
def reset_permissoes(role: str, admin: dict = Depends(require_admin)) -> dict:
    users_db.reset_role_permissions(role)
    users_db.audit(admin["username"], admin["role"], "reset_permissoes", f"role={role}")
    return {"ok": True, "role": role}


# --- Onboarding ---

@router.post("/me/onboard")
def completar_onboard(user: dict = Depends(current_user)) -> dict:
    users_db.update_user(user["id"], onboarded=1)
    users_db.audit(user["username"], user["role"], "onboard_completo")
    return {"ok": True}
