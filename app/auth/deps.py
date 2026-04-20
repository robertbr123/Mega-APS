"""Dependências FastAPI para exigir auth e checar roles."""
from __future__ import annotations

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.auth.security import decode_token
from app.auth.users_db import get_user

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


# Hierarquia de permissão
CLINICAL_ROLES    = {"admin", "medico", "enfermeiro", "odonto"}
READ_ROLES        = {"admin", "gestor", "medico", "enfermeiro", "odonto", "tecnico", "acs"}
EDIT_USERS_ROLES  = {"admin"}
GESTOR_ROLES      = {"admin", "gestor"}


def current_user(token: str | None = Depends(oauth2_scheme)) -> dict:
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Não autenticado",
                            headers={"WWW-Authenticate": "Bearer"})
    payload = decode_token(token)
    if not payload or not payload.get("sub"):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token inválido")
    user = get_user(payload["sub"])
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Usuário inexistente ou inativo")
    # sanitiza: nunca retornar hash da senha
    user.pop("password_hash", None)
    return user


def require_role(*roles: str):
    def _check(user: dict = Depends(current_user)) -> dict:
        if user.get("role") not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN,
                                f"Acesso negado. Requer: {', '.join(roles)}")
        return user
    return _check


def require_any_of(roles: set[str]):
    def _check(user: dict = Depends(current_user)) -> dict:
        if user.get("role") not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN,
                                f"Acesso negado. Requer: {', '.join(sorted(roles))}")
        return user
    return _check


def require_read(user: dict = Depends(current_user)) -> dict:
    if user.get("role") not in READ_ROLES:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Sem permissão de leitura")
    return user


def require_admin(user: dict = Depends(current_user)) -> dict:
    if user.get("role") != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Apenas admin")
    return user
