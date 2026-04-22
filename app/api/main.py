"""API FastAPI â€” Mega APS."""
from __future__ import annotations

from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from datetime import date

from app.config import settings
from app.db.connection import ping
from app.indicadores.registry import INDICADORES, COMPONENTES
from app.relatorios import bpa, cadastro, paciente, pse, territorio, alertas, meta, inconsistencias, recalls, pdfgen
from app.relatorios import medicamentos, sisvan, encaminhamentos, idoso, financeiro
from app.relatorios import bolsa_familia, atencao_domiciliar, vulnerabilidade
from app.admin import mvs
from fastapi.responses import Response
from app.api.routes_auth import router as auth_router
from app.auth.deps import require_read, require_admin, current_user
from app.auth import users_db
from app.auth.scope import user_scope, filtrar_linhas, paginar
from app import config_store
from app.licenca import iniciar_verificacao_periodica
from app.licenca.middleware import LicencaMiddleware
from app.licenca.rotas import router as licenca_router

config_store.init()

users_db.init_db()

app = FastAPI(
    title="Mega APS",
    description="Mega APS â€” Plataforma integrada de gestÃ£o da AtenÃ§Ã£o PrimÃ¡ria Ã  SaÃºde",
    version="0.1.0",
)

# Sub-app que concentra todos os endpoints de API sob /api
api = FastAPI(title="Mega APS API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173",
                   "http://localhost:8080", "http://127.0.0.1:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware de licenÃ§a: bloqueia endpoints se licenÃ§a invÃ¡lida
api.add_middleware(LicencaMiddleware)

# Inicia verificaÃ§Ã£o periÃ³dica da licenÃ§a (thread daemon)
@app.on_event("startup")
def _iniciar_licenca() -> None:
    iniciar_verificacao_periodica()
    # PrÃ©-aquece o cache de indicadores em background (15s delay)
    from app.indicadores.warmup import iniciar as _warmup
    _warmup()

api.include_router(auth_router)
api.include_router(licenca_router)

# Monta o sub-app de API em /api
app.mount("/api", api)

# Serve o frontend compilado (frontend/dist)
_DIST = Path("./frontend/dist").resolve()
if _DIST.exists():
    app.mount("/assets", StaticFiles(directory=str(_DIST / "assets")), name="assets")

# SPA fallback — deve ser o ULTIMO handler registrado no app principal
@app.get("/{full_path:path}", include_in_schema=False)
def spa_fallback(full_path: str):
    index = _DIST / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return {"error": "frontend nao encontrado"}
