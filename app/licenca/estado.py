"""Estado da licença (singleton em memória, carregado no boot)."""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any


@dataclass
class LicencaEstado:
    ibge: str = ""
    cidade: str = ""
    uf: str = ""
    cliente: str = ""
    valido: bool = False
    status: str = "desconhecido"   # ativa | suspensa | expirada | trial_esgotado
    trial: bool = False
    expira_em: str = ""            # YYYY-MM-DD
    modulos: list[str] = field(default_factory=list)
    motivo: str = ""
    erro_comunicacao: str = ""
    ultima_verificacao: str = ""   # ISO
    # Dados de contato vindos do servidor administrador
    contato_email: str = ""
    contato_whatsapp: str = ""
    contato_logo_url: str = ""
    contato_nome_sistema: str = "Mega APS"
    contato_mensagem: str = ""
    # Dados de atualização vindos do servidor administrador
    versao_disponivel: str = ""   # versão mais recente disponível; vazia = sem atualização
    url_download: str = ""         # URL do ZIP da nova versão (GitHub Releases)

    def dias_restantes(self) -> int:
        if not self.expira_em:
            return -1
        try:
            d = date.fromisoformat(self.expira_em)
            return (d - date.today()).days
        except Exception:
            return -1

    def expirando_em_breve(self, dias_aviso: int = 30) -> bool:
        dr = self.dias_restantes()
        return self.valido and 0 <= dr <= dias_aviso

    def to_dict(self) -> dict[str, Any]:
        return {
            "ibge": self.ibge,
            "cidade": self.cidade,
            "uf": self.uf,
            "cliente": self.cliente,
            "valido": self.valido,
            "status": self.status,
            "trial": self.trial,
            "expira_em": self.expira_em,
            "modulos": self.modulos,
            "motivo": self.motivo,
            "erro_comunicacao": self.erro_comunicacao,
            "dias_restantes": self.dias_restantes(),
            "expirando_em_breve": self.expirando_em_breve(),
            "ultima_verificacao": self.ultima_verificacao,
            "contato_email": self.contato_email,
            "contato_whatsapp": self.contato_whatsapp,
            "contato_logo_url": self.contato_logo_url,
            "contato_nome_sistema": self.contato_nome_sistema,
            "contato_mensagem": self.contato_mensagem,
            "versao_disponivel": self.versao_disponivel,
            "url_download": self.url_download,
        }
