"""Contrato comum a todos os indicadores do Previne Brasil (ISF)."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field, asdict
from datetime import date
from typing import Any


@dataclass
class ResultadoIndicador:
    codigo: str
    nome: str
    ano: int
    quadrimestre: int
    numerador: int
    denominador: int
    meta: float
    componente: str = "ISF"
    bloco: str = ""
    valor: float = field(init=False)
    invertido: bool = False  # True = menor é melhor (ex: taxa de exodontias)
    nota_tecnica: str = ""
    detalhes: list[dict[str, Any]] = field(default_factory=list)
    calculado_em: date = field(default_factory=date.today)
    # Distribuição por status (para o frontend mostrar 3 cores)
    qt_atingiu: int = 0
    qt_nao_alcancou: int = 0
    qt_pendente: int = 0
    # Modelo de financiamento: "LEGADO" (Previne Brasil/ISF) | "VIGENTE" (SIAPS)
    modelo: str = field(init=False, default="VIGENTE")
    # Conceito do modelo vigente (Ótimo/Bom/Suficiente/Regular). Vazio enquanto
    # os cortes da NT 6/2025 não estiverem preenchidos em faixas.FAIXAS.
    conceito: str = field(init=False, default="")
    conceito_label: str = field(init=False, default="")
    conceito_valor: float = field(init=False, default=0.0)
    # Escore do CVAT (Componente II) — 0 nos indicadores de Qualidade
    escore: float = field(init=False, default=0.0)

    def __post_init__(self) -> None:
        # ISF = Previne Brasil (encerrado) → legado; demais componentes = vigente
        self.modelo = "LEGADO" if self.componente == "ISF" else "VIGENTE"
        # Escala do valor: percentual (100*num/den) ou média (num/den, ex. M1)
        from app.indicadores.faixas import escala_indicador, classificar_indicador, CONCEITO_LABEL
        if not self.denominador:
            self.valor = 0.0
        elif escala_indicador(self.codigo) == "media":
            self.valor = round(self.numerador / self.denominador, 2)
        else:
            self.valor = round(100 * self.numerador / self.denominador, 2)
        # Conceito só existe no modelo vigente e quando os cortes estão preenchidos
        if self.modelo == "VIGENTE":
            self.conceito, self.conceito_valor = classificar_indicador(
                self.codigo, self.valor, self.invertido
            )
            self.conceito_label = CONCEITO_LABEL.get(self.conceito, "")

    def atingiu_meta(self) -> bool:
        # Indicador invertido = quanto menor, melhor (meta é teto, não piso)
        return self.valor <= self.meta if self.invertido else self.valor >= self.meta

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["calculado_em"] = self.calculado_em.isoformat()
        d["atingiu_meta"] = self.atingiu_meta()
        return d


class IndicadorBase(ABC):
    codigo: str = ""
    nome: str = ""
    componente: str = "ISF"   # ISF | QUALIDADE | SAUDE_BUCAL | EMULTI | VINCULO
    bloco: str = ""           # ex: C (eSF), B (eSB), M (eMulti)
    descricao_numerador: str = ""
    descricao_denominador: str = ""
    meta: float = 0.0
    invertido: bool = False   # True = quanto menor melhor (ex: B3 exodontias)
    nota_tecnica: str = ""

    def __init__(self, ano: int, quadrimestre: int) -> None:
        if quadrimestre not in (1, 2, 3):
            raise ValueError("quadrimestre deve ser 1, 2 ou 3")
        self.ano = ano
        self.quadrimestre = quadrimestre

    @property
    def periodo(self) -> tuple[date, date]:
        q = self.quadrimestre
        inicio = date(self.ano, (q - 1) * 4 + 1, 1)
        fim_mes = q * 4
        if fim_mes == 12:
            fim = date(self.ano, 12, 31)
        else:
            proximo = date(self.ano, fim_mes + 1, 1)
            fim = date(proximo.year, proximo.month, 1)
            from datetime import timedelta
            fim = fim - timedelta(days=1)
        return inicio, fim

    @abstractmethod
    def calcular(self) -> ResultadoIndicador: ...
