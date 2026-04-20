"""Cliente de licenciamento — chama o servidor administrador e valida assinatura RSA."""
from app.licenca.cliente import estado_atual, verificar_agora, iniciar_verificacao_periodica
from app.licenca.estado import LicencaEstado

__all__ = ["estado_atual", "verificar_agora", "iniciar_verificacao_periodica", "LicencaEstado"]
