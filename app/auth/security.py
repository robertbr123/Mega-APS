"""Hash de senha e emissão/validação de JWT."""
from __future__ import annotations

import os
import secrets
from datetime import datetime, timedelta
from pathlib import Path

from jose import jwt, JWTError
from passlib.context import CryptContext

ALGORITHM = "HS256"
TOKEN_EXPIRE_MIN = int(os.getenv("AUTH_TOKEN_EXPIRE_MIN", "720"))  # 12h

_SECRET_FILE = Path(__file__).resolve().parents[2] / ".secret_key"


def _get_secret() -> str:
    env = os.getenv("AUTH_SECRET_KEY")
    if env:
        return env
    if not _SECRET_FILE.exists():
        _SECRET_FILE.write_text(secrets.token_urlsafe(48), encoding="utf-8")
    return _SECRET_FILE.read_text(encoding="utf-8").strip()


SECRET_KEY = _get_secret()

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(pw: str) -> str:
    return pwd.hash(pw)


def verify_password(pw: str, hashed: str) -> bool:
    return pwd.verify(pw, hashed)


def create_token(sub: str, role: str, extra: dict | None = None) -> str:
    exp = datetime.utcnow() + timedelta(minutes=TOKEN_EXPIRE_MIN)
    payload = {"sub": sub, "role": role, "exp": exp}
    if extra:
        payload.update(extra)
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        return None
