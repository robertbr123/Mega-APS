"""Componente II — Vínculo e Acompanhamento Territorial (CVAT).

Metodologia OFICIAL — Nota Metodológica DESCO/SAPS/MS (SEI 25000.178857/2024-41,
Portaria SAPS/MS nº 161/2024 · Portaria GM/MS nº 3.493/2024). Todos os números
abaixo são transcritos diretamente do documento oficial.

Estrutura: Escore Final = Escore Cadastro (X) + Escore Acompanhamento (Y).
  - Cadastro:        escore de 0,75 a 3,00
  - Acompanhamento:  escore de 1,75 a 7,00 (+ bônus satisfação, teto 7,00)
  - Total máximo:    10,00

IMPORTANTE: isto SUBSTITUI a aproximação atual V1/V2/V3 do módulo vinculo.py.
"""
from __future__ import annotations

# Rótulo/valor do conceito são compartilhados com o motor da Qualidade (faixas.py)
# para manter uma única fonte de verdade dos nomes "Ótimo/Bom/Suficiente/Regular".
# vinculo.py consome via cv.CONCEITO_LABEL / cv.CONCEITO_VALOR.
from app.indicadores.faixas import CONCEITO_LABEL, CONCEITO_VALOR  # noqa: F401

# ---------------------------------------------------------------------------
# DIMENSÃO CADASTRO
# ---------------------------------------------------------------------------
# Fator de multiplicação por tipo de cadastro (item 3.2.1.2).
#   - "identificado" (cadastro rápido / atendimento avulso): NÃO conta.
#   - MICI (cadastro individual): 0,75
#   - MICI + MICDT (individual + domiciliar/territorial, ambos atualizados 24m): 1,5
FATOR_CADASTRO = {
    "individual": 0.75,        # só MICI
    "individual_domiciliar": 1.5,  # MICI + MICDT
}

# Índice ponderado cadastro (item 3.2.2):
#   X = [ (nº só MICI × 0,75) + (nº MICI+MICDT × 1,5) ] / pop_parametro × 100
# Escore por faixa (item 3.2.3):
ESCORE_CADASTRO = [
    (85.0, 3.00, "OTIMO"),       # > 85
    (65.0, 2.25, "BOM"),         # 65 a 84,9
    (45.0, 1.50, "SUFICIENTE"),  # 45 a 64,9
    (0.0,  0.75, "REGULAR"),     # < 45
]

# ---------------------------------------------------------------------------
# DIMENSÃO ACOMPANHAMENTO
# ---------------------------------------------------------------------------
# Pessoa acompanhada = > 1 contato assistencial em 12 meses (≥ 1 atendimento).
# Ponderação por vulnerabilidade (item 3.3.2):
PESO_VULNERABILIDADE = {
    "sem_criterio": 1.0,                 # A
    "idoso_ou_crianca": 1.2,             # B (idade ≤ 5 anos OU ≥ 60 anos)
    "bpc_ou_pbf": 1.3,                   # C (beneficiário PBF ou BPC)
    "idoso_crianca_e_bpc_pbf": 2.5,      # D (ambos)
}

# Índice ponderado acompanhamento (item 3.3.3):
#   Y = (A + B + C + D) / (pop_parametro ou IBGE) × 100
# Escore por faixa (item 3.3.4):
ESCORE_ACOMPANHAMENTO = [
    (85.0, 7.00, "OTIMO"),       # > 85
    (65.0, 5.25, "BOM"),         # 65 a 84,9
    (45.0, 3.50, "SUFICIENTE"),  # 45 a 64,9
    (0.0,  1.75, "REGULAR"),     # < 45
]

# Bônus Satisfação do Usuário — Meu SUS Digital (item 3.3.5.1).
#   ≥ 1 avaliação e < 5% dos atendimentos avaliados: +0,15
#   ≥ 5% dos atendimentos avaliados:                 +0,30
#   Teto do escore de acompanhamento após bônus:     7,00 (excedente ignorado)
BONUS_SATISFACAO = {"menor_5pct": 0.15, "maior_igual_5pct": 0.30}
TETO_ACOMPANHAMENTO = 7.00

# ---------------------------------------------------------------------------
# POPULAÇÃO DE PARÂMETRO POR EQUIPE (Anexo XCIX, item 3.2.2.1)
#   chave = porte populacional do município; valores por tipo de equipe.
#   Se a população do município < parâmetro, usa a população IBGE (item 3.2.2.2).
# ---------------------------------------------------------------------------
POP_PARAMETRO = {
    "ate_20mil":      {"eSF": 2000, "eAP30h": 1500, "eAP20h": 1000},
    "20mil_50mil":    {"eSF": 2500, "eAP30h": 1875, "eAP20h": 1250},
    "50mil_100mil":   {"eSF": 2750, "eAP30h": 2063, "eAP20h": 1375},
    "acima_100mil":   {"eSF": 3000, "eAP30h": 2250, "eAP20h": 1500},
}

# ---------------------------------------------------------------------------
# CLASSIFICAÇÃO FINAL DO COMPONENTE II (item 3.4)
#   Escore Final = X + Y  (0 a 10)
# ---------------------------------------------------------------------------
CLASSIFICACAO_FINAL = [
    (8.5, "OTIMO"),       # > 8,5
    (7.0, "BOM"),         # 7 a 8,5
    (5.0, "SUFICIENTE"),  # 5,0 a 6,9
    (0.0, "REGULAR"),     # < 5,0
]

# Regra §5º Art.11: se ultrapassar o limite máximo de pessoas cadastradas,
# a classificação fica limitada a no máximo "Bom".
TETO_SE_EXCEDE_CADASTRO = "BOM"


def escore_por_faixa(resultado: float, tabela: list[tuple[float, float, str]]) -> tuple[float, str]:
    """Dado o % (0–100+), retorna (escore, conceito) conforme a tabela da dimensão."""
    for limite, escore, conceito in tabela:
        if resultado > limite:
            return escore, conceito
    ultimo = tabela[-1]
    return ultimo[1], ultimo[2]


def classificar_final(escore_final: float) -> str:
    for limite, conceito in CLASSIFICACAO_FINAL:
        if escore_final > limite:
            return conceito
    return "REGULAR"
