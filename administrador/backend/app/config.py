"""Configurações do servidor administrador."""
from __future__ import annotations
import os

# PostgreSQL (fornecido pelo Dokploy)
# Ex: postgres://admin:senha@postgres:5432/administrador
DATABASE_URL = os.getenv("DATABASE_URL", "postgres://postgres:postgres@localhost:5432/administrador")

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin")
JWT_SECRET = os.getenv("JWT_SECRET", "insecure-change-me")
JWT_ALGO = "HS256"
JWT_EXPIRE_HOURS = 24

CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",") if o.strip()]

TRIAL_DIAS = int(os.getenv("TRIAL_DIAS", "30"))
