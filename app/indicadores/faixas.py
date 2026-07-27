"""Tabelas de faixa de desempenho (conceito) e pesos por indicador.

Modelo VIGENTE de cofinanciamento federal da APS — NT 6/2025-DEAPS/SAPS/MS
(Componente Qualidade e Componente Vínculo/CVAT). Substitui o pagamento por
desempenho do Previne Brasil (bloco ISF), que passa a ser LEGADO.

--------------------------------------------------------------------------
MECÂNICA OFICIAL (travada — não muda com o PDF):

  1. Cada indicador recebe um CONCEITO conforme o % alcançado:
        Ótimo  → 1.00
        Bom    → 0.75
        Suficiente → 0.50
        Regular    → 0.25
  2. Nota do componente = 10 * Σ(valor_conceito * peso) / Σ(peso)
  3. A nota final (0–10) define a CLASSIFICAÇÃO do componente, com bandas
     DIFERENTES por componente (ver BANDAS_COMPONENTE).

--------------------------------------------------------------------------
O QUE FALTA PREENCHER (vem da NT 6/2025 / fichas técnicas em PDF):

  * `peso`   de cada indicador (peso 1, 2, ...).
  * `cortes` = limites de % que definem cada conceito.

Enquanto `cortes`/`peso` estiverem em None, o conceito NÃO é calculado
(o indicador continua usando o `atingiu_meta` antigo, sem quebrar nada).
"""
from __future__ import annotations

# Conceito → valor (oficial, não mexer)
CONCEITO_VALOR: dict[str, float] = {
    "OTIMO": 1.00,
    "BOM": 0.75,
    "SUFICIENTE": 0.50,
    "REGULAR": 0.25,
}

CONCEITO_LABEL: dict[str, str] = {
    "OTIMO": "Ótimo",
    "BOM": "Bom",
    "SUFICIENTE": "Suficiente",
    "REGULAR": "Regular",
}

# Bandas da nota final (0–10) por componente — oficial (NT 6/2025).
# Lista do melhor ao pior: (limite_inferior_inclusive, conceito).
BANDAS_COMPONENTE: dict[str, list[tuple[float, str]]] = {
    "QUALIDADE":   [(7.51, "OTIMO"), (5.0, "BOM"), (2.6, "SUFICIENTE"), (0.0, "REGULAR")],
    "SAUDE_BUCAL": [(7.51, "OTIMO"), (5.0, "BOM"), (2.6, "SUFICIENTE"), (0.0, "REGULAR")],
    "EMULTI":      [(7.51, "OTIMO"), (5.0, "BOM"), (2.6, "SUFICIENTE"), (0.0, "REGULAR")],
    "VINCULO":     [(8.51, "OTIMO"), (7.0, "BOM"), (5.0, "SUFICIENTE"), (0.0, "REGULAR")],
}

# --------------------------------------------------------------------------
# TABELA POR INDICADOR — item 30 "Parâmetro" da ficha técnica de cada indicador.
#
# Formato de cada entrada:
#   "peso":   float | None   -> peso do indicador (NT 6/2025)
#   "escala": "percentual" (padrão, valor = 100*num/den) | "media" (valor = num/den)
#   "cortes": INTERVALOS por conceito, OU None enquanto não preenchido.
#             Cada conceito -> (limite_inferior_EXCLUSIVO, limite_superior_INCLUSIVO).
#             Use None no limite superior para "sem teto".
#             REGULAR é sempre o "resto" (não precisa intervalo) — cobre tanto
#             valores baixos quanto altos demais (indicadores de janela, ex. C1).
#             Ex. C1:  OTIMO (50,70]  BOM (30,50]  SUFICIENTE (10,30]  -> resto = Regular
# --------------------------------------------------------------------------
# PESOS: confirmados na NT 6/2025-DEAPS/SAPS/MS (Quadros 2, 3 e 4). Somam 10
#        em cada bloco. Os `cortes` (% → conceito) NÃO estão nesta NT — vêm das
#        fichas técnicas / notas metodológicas de cada indicador. Ver README abaixo.
FAIXAS: dict[str, dict] = {
    # ---- Bloco C — eSF/eAP (Quadro 2, total peso = 10) ----
    # C1 Mais Acesso — cobertura % (nº com atendimento ÷ cadastrados). Quanto MAIOR,
    # melhor; alinhado à meta 70% (≥70 = Ótimo). Borda inferior do Ótimo inclusiva.
    "C1": {"peso": 1, "cortes": {"OTIMO": (70, None, True, True), "BOM": (50, 70), "SUFICIENTE": (30, 50)}},
    # C2 pontuação 0-100 (boas práticas). Ficha C2 item 30.
    "C2": {"peso": 2, "cortes": {"OTIMO": (75, None), "BOM": (50, 75), "SUFICIENTE": (25, 50)}},
    # C3 pontuação 0-100 (boas práticas). Ficha C3 item 30.
    "C3": {"peso": 2, "cortes": {"OTIMO": (75, None), "BOM": (50, 75), "SUFICIENTE": (25, 50)}},
    # C4 pontuação 0-100 (boas práticas). Ficha C4 item 30.
    "C4": {"peso": 1, "cortes": {"OTIMO": (75, None), "BOM": (50, 75), "SUFICIENTE": (25, 50)}},
    # C5 pontuação 0-100 (boas práticas). Ficha C5 item 30.
    "C5": {"peso": 1, "cortes": {"OTIMO": (75, None), "BOM": (50, 75), "SUFICIENTE": (25, 50)}},
    # C6 pontuação 0-100 (boas práticas). Ficha C6 item 30.
    "C6": {"peso": 1, "cortes": {"OTIMO": (75, None), "BOM": (50, 75), "SUFICIENTE": (25, 50)}},
    # C7 pontuação 0-100 (boas práticas). Ficha C7 item 30.
    "C7": {"peso": 2, "cortes": {"OTIMO": (75, None), "BOM": (50, 75), "SUFICIENTE": (25, 50)}},
    # ---- Bloco B — Saúde Bucal eSB (Quadro 3, total peso = 10) ----
    # ATENÇÃO: no app (qualidade_b.py) e nas fichas oficiais, B4=Escovação e
    # B5=Procedimentos — ordem INVERTIDA em relação ao Quadro 3 da NT 6/2025.
    # Os pesos seguem o NOME do indicador: Procedimentos=2, Escovação=1.
    # B1 1ª consulta odontológica programada (%, escala baixa). Ficha B1 item 30.
    "B1": {"peso": 2, "cortes": {"OTIMO": (1.25, None), "BOM": (0.75, 1.25), "SUFICIENTE": (0.25, 0.75)}},
    # B2 Tratamento concluído (%). Ficha B2 item 30.
    "B2": {"peso": 2, "cortes": {"OTIMO": (75, None), "BOM": (50, 75), "SUFICIENTE": (25, 50)}},
    # B3 Taxa de exodontias — JANELA invertida, borda [inf,sup). Ficha B3 item 30:
    # Ótimo ≥3 e <10; Bom ≥10 e <12; Suficiente ≥12 e <14; Regular <3 ou ≥14.
    "B3": {"peso": 2, "borda": "inf",
           "cortes": {"OTIMO": (3, 10), "BOM": (10, 12), "SUFICIENTE": (12, 14)}},
    # B4 Escovação supervisionada 6-12a (%, escala baixa). Ficha B4 item 30.
    "B4": {"peso": 1, "cortes": {"OTIMO": (1, None), "BOM": (0.5, 1), "SUFICIENTE": (0.25, 0.5)}},
    # B5 Procedimentos preventivos — JANELA com bordas MISTAS. Ficha B5 item 30:
    # Ótimo ≥65 e ≤85; Bom ≥55 e <65; Suficiente ≥40 e <55; Regular <40 ou >85.
    "B5": {"peso": 2, "cortes": {
        "OTIMO": (65, 85, True, True),
        "BOM": (55, 65, True, False),
        "SUFICIENTE": (40, 55, True, False)}},
    # B6 Tratamento Restaurador Atraumático (ART) (%, escala baixa). Ficha B6 item 30.
    "B6": {"peso": 1, "cortes": {"OTIMO": (8, None), "BOM": (6, 8), "SUFICIENTE": (3, 6)}},
    # ---- Bloco M — eMulti (Quadro 4, total peso = 10) ----
    # M1 é MÉDIA (não %): valor = num/den. Ficha M1 item 30.
    "M1": {"peso": 6, "escala": "media",
           "cortes": {"OTIMO": (3, None), "BOM": (2, 3), "SUFICIENTE": (1, 2)}},
    # M2 é % (proporção de ações compartilhadas). Ficha M2 item 30.
    "M2": {"peso": 4, "cortes": {"OTIMO": (5, None), "BOM": (2.5, 5), "SUFICIENTE": (1, 2.5)}},
    # ---- Componente Vínculo / CVAT (Comp. II) ----
    # ATENÇÃO: a NT 6/2025 estrutura o Comp. II como Dimensão Cadastro +
    # Dimensão Acompanhamento + Bônus Satisfação do Usuário — NÃO como V1/V2/V3.
    # Metodologia detalhada na Portaria SAPS/MS 161/2024 (a conferir).
    "V1": {"peso": None, "cortes": None},
    "V2": {"peso": None, "cortes": None},
    "V3": {"peso": None, "cortes": None},
}


def escala_indicador(codigo: str) -> str:
    """Retorna 'percentual' (padrão) ou 'media' — como o valor do indicador é medido."""
    return FAIXAS.get(codigo, {}).get("escala", "percentual")


def classificar_indicador(codigo: str, valor: float, invertido: bool = False) -> tuple[str, float]:
    """Dado o valor alcançado, retorna (CONCEITO, valor_conceito) por INTERVALOS.

    Cada conceito tem um intervalo (inferior_exclusivo, superior_inclusivo].
    REGULAR é o "resto" — cobre valores baixos E altos demais (janela, ex. C1).
    Retorna ("", 0.0) enquanto os cortes não estiverem preenchidos (mantém o
    comportamento antigo de meta no front).
    """
    cfg = FAIXAS.get(codigo)
    if not cfg:
        return "", 0.0
    cortes = cfg.get("cortes")
    if not cortes:
        return "", 0.0
    # Convenção de borda padrão do indicador:
    #   "sup" (padrão) = (inferior_excl, superior_incl] — ex. "> 50 e ≤ 70".
    #   "inf"          = [inferior_incl, superior_excl)  — ex. "≥ 3 e < 10" (B3).
    # Cada intervalo pode ser (lo, hi) [usa a borda do indicador] OU um 4-tuple
    # explícito (lo, hi, lo_incl, hi_incl) para fronteiras mistas (ex. B5).
    borda = cfg.get("borda", "sup")
    for conceito in ("OTIMO", "BOM", "SUFICIENTE"):
        faixa = cortes.get(conceito)
        if not faixa:
            continue
        if len(faixa) == 4:
            lo, hi, lo_incl, hi_incl = faixa
        else:
            lo, hi = faixa
            lo_incl, hi_incl = (True, False) if borda == "inf" else (False, True)
        ge_lo = (valor >= lo) if lo_incl else (valor > lo)
        le_hi = True if hi is None else ((valor <= hi) if hi_incl else (valor < hi))
        if ge_lo and le_hi:
            return conceito, CONCEITO_VALOR[conceito]
    # Fora de todos os intervalos = Regular (baixo demais OU alto demais)
    return "REGULAR", CONCEITO_VALOR["REGULAR"]


def nota_componente(resultados: list) -> float:
    """Nota 0–10 do componente = 10 * Σ(valor*peso) / Σ(peso).

    Considera apenas indicadores com peso e conceito definidos.
    Aceita tanto objetos ResultadoIndicador quanto dicts (to_dict()), pois o
    endpoint da API trabalha com os dicts serializados.
    """
    def _campo(r, nome, default=None):
        return r.get(nome, default) if isinstance(r, dict) else getattr(r, nome, default)

    soma_peso = 0.0
    soma_val = 0.0
    for r in resultados:
        cfg = FAIXAS.get(_campo(r, "codigo", ""), {})
        peso = cfg.get("peso")
        valor_conceito = _campo(r, "conceito_valor", 0.0) or 0.0
        if peso and _campo(r, "conceito", ""):
            soma_peso += peso
            soma_val += valor_conceito * peso
    if not soma_peso:
        return 0.0
    return round(10 * soma_val / soma_peso, 2)


def classificar_componente(componente: str, nota: float) -> tuple[str, str]:
    """Dada a nota 0–10, retorna (CONCEITO, label) conforme as bandas do componente."""
    bandas = BANDAS_COMPONENTE.get(componente)
    if not bandas:
        return "", ""
    for limite, conceito in bandas:
        if nota >= limite:
            return conceito, CONCEITO_LABEL[conceito]
    return "REGULAR", CONCEITO_LABEL["REGULAR"]
