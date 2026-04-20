"""Autenticação do painel admin (JWT + bcrypt)."""
from __future__ import annotations
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

from app import config

_pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/admin/login", auto_error=False)


def hash_senha(senha: str) -> str:
    return _pwd.hash(senha)


def verificar_senha(plano: str, hash_: str) -> bool:
    try:
        return _pwd.verify(plano, hash_)
    except Exception:
        return False


def criar_token(subject: str) -> str:
    payload = {
        "sub": subject,
        "exp": datetime.now(timezone.utc) + timedelta(hours=config.JWT_EXPIRE_HOURS),
    }
    return jwt.encode(payload, config.JWT_SECRET, algorithm=config.JWT_ALGO)


def decodificar_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, config.JWT_SECRET, algorithms=[config.JWT_ALGO])
    except JWTError:
        return None


def autenticar_admin(username: str, senha: str) -> bool:
    """Compara com credenciais do ambiente (modelo simples — 1 admin)."""
    return username == config.ADMIN_USERNAME and senha == config.ADMIN_PASSWORD


def admin_atual(token: str | None = Depends(oauth2_scheme)) -> dict:
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Não autenticado",
                            headers={"WWW-Authenticate": "Bearer"})
    payload = decodificar_token(token)
    if not payload:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token inválido")
    return {"username": payload["sub"]}
