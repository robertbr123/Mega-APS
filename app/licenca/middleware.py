"""Middleware FastAPI que bloqueia acesso quando licença inválida/expirada.

Permite sempre:
 - /health
 - /licenca/*    (status da licença, útil pro frontend renderizar tela de bloqueio)
 - /auth/login   (pra admin local poder entrar e tentar renovar)
 - /municipio    (telas iniciais que consultam info do município)
"""
from __future__ import annotations
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.licenca.cliente import estado_atual

_WHITELIST_PREFIXES = (
    "/health",
    "/licenca",
    "/auth",            # login, me, users, perfis, audit — tudo de autenticação/admin
    "/municipio",
    "/docs",
    "/openapi.json",
    "/redoc",
    "/painel/config-publica",
    "/painel/logo",
    "/painel/eventos",
)


class LicencaMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Usa scope["path"] em vez de request.url.path porque este sub-app é montado
        # em /api — request.url.path retornaria /api/auth/..., mas scope["path"]
        # já vem com o prefixo de montagem removido: /auth/...
        path = request.scope.get("path", request.url.path)
        if path.startswith(_WHITELIST_PREFIXES):
            return await call_next(request)

        est = estado_atual()
        if not est.valido:
            return JSONResponse(
                status_code=402,   # Payment Required
                content={
                    "detail": "Licença inválida ou expirada",
                    "licenca": est.to_dict(),
                },
            )
        return await call_next(request)
