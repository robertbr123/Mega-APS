"""Endpoints expostos sobre o estado da licença — consumidos pelo frontend."""
from fastapi import APIRouter

from app.licenca.cliente import estado_atual, verificar_agora

router = APIRouter(prefix="/licenca", tags=["licenca"])


@router.get("/status")
def status() -> dict:
    """Retorna estado atual da licença (sem precisar rechecar)."""
    return estado_atual().to_dict()


@router.post("/revalidar")
def revalidar() -> dict:
    """Força uma nova consulta ao servidor administrador (admin pode forçar)."""
    est = verificar_agora()
    return est.to_dict()
