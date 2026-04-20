"""PSE — Programa Saúde na Escola.

Ciclo 2025/2026 · NT SAPS/MS nº 30/2024.

14 ações (5 prioritárias: cultura de paz, saúde sexual/reprodutiva, saúde bucal,
saúde mental, verificação vacinal), registradas via FAC (Ficha de Atividade
Coletiva) no e-SUS APS com nu_uuid_ficha e INEP da escola.

Indicadores:
- PSE-1: % escolas pactuadas que realizaram qualquer ação do PSE
- PSE-2: % escolas pactuadas que realizaram pelo menos 1 ação prioritária
"""
from __future__ import annotations

from app.db.connection import query


# As 14 ações por código de prática_saude OU tema_para_saude (e-SUS usa códigos)
# Fontes: tb_pratica_saude e tb_tema_para_saude.
#
# Prática (tb_pratica_saude): 2 (fluor), 9 (escovação), 20 (antropometria),
#                             22 (auditiva), 23 (linguagem), 24 (vacinal)...
# Tema p/ saúde (tb_tema_para_saude): códigos para cada ação.
#
# Abaixo mapeamos cada ação para os códigos que o e-SUS usa. Os códigos podem
# variar por versão — ajustar conforme NT vigente.
ACOES_PSE = [
    ("1",  "Saúde Ambiental",                              False, []),
    ("2",  "Combate ao Aedes",                             False, []),
    ("3",  "Promoção da Atividade Física",                 False, []),
    ("4",  "Alimentação Saudável e Prev. Obesidade",       True,  []),
    ("5",  "Cultura de Paz e Direitos Humanos",            True,  []),
    ("6",  "Prevenção de Violências e Acidentes",          False, []),
    ("7",  "Prevenção de Doenças Negligenciadas",          False, []),
    ("8",  "Verificação da Situação Vacinal",              True,  [24]),
    ("9",  "Saúde Sexual, Reprodutiva e Prev. HIV/IST",    True,  []),
    ("10", "Prev. Álcool, Tabaco e Drogas",                False, []),
    ("11", "Saúde Bucal",                                  True,  [2, 9]),
    ("12", "Saúde Auditiva",                               False, [22]),
    ("13", "Saúde Ocular",                                 False, []),
    ("14", "Saúde Mental",                                 True,  []),
]


def escolas_pactuadas() -> list[dict]:
    """Lista INEP distintos que aparecem em atividade coletiva (aproxima pactuação)."""
    return query("""
        SELECT DISTINCT i.no_estabelecimento AS escola, i.nu_identificador AS nu_inep
        FROM tb_dim_inep i
        JOIN tb_fat_atividade_coletiva a ON a.co_dim_inep = i.co_seq_dim_inep
        WHERE i.nu_identificador IS NOT NULL
        ORDER BY i.no_estabelecimento
    """)


def atividades_por_escola(ini, fim) -> list[dict]:
    return query("""
        SELECT
            i.nu_identificador AS nu_inep,
            i.no_estabelecimento AS escola,
            COUNT(*) AS qt_atividades,
            COUNT(DISTINCT t.dt_registro) AS dias_com_acao,
            MAX(t.dt_registro) AS ultima,
            STRING_AGG(DISTINCT a.ds_filtro_tema_para_saude, ' | ') AS temas,
            STRING_AGG(DISTINCT a.ds_filtro_pratica_em_saude, ' | ') AS praticas
        FROM tb_fat_atividade_coletiva a
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = a.co_dim_tempo
        JOIN tb_dim_inep  i ON i.co_seq_dim_inep  = a.co_dim_inep
        WHERE t.dt_registro BETWEEN %(ini)s AND %(fim)s
          AND COALESCE(a.st_pse_educacao, 0) = 1  -- marcadas como PSE
        GROUP BY i.nu_identificador, i.no_estabelecimento
        ORDER BY qt_atividades DESC
    """, {"ini": ini, "fim": fim})


def calcular_indicadores(ini, fim) -> dict:
    escolas = escolas_pactuadas()
    total = len(escolas) or 1
    atv = atividades_por_escola(ini, fim)

    com_acao = len({a["nu_inep"] for a in atv if a["qt_atividades"] > 0})

    # Prioritária = saúde bucal (pratica 2/9), vacinal (24) ou tema prioritário
    com_prioritaria = 0
    prio_codes_pratica = ("|2|", "|9|", "|24|")
    # Temas prioritários aproximados (se houver): "cultura de paz", "mental", "sexual"
    prio_keywords = ("CULTURA DE PAZ", "MENTAL", "SEXUAL", "VACINAL", "BUCAL")
    for a in atv:
        temas = (a.get("temas") or "").upper()
        praticas = a.get("praticas") or ""
        if any(k in praticas for k in prio_codes_pratica) or any(k in temas for k in prio_keywords):
            com_prioritaria += 1

    return {
        "ini": str(ini), "fim": str(fim),
        "escolas_pactuadas": len(escolas),
        "PSE_1": {
            "codigo": "PSE-1",
            "nome": "% escolas pactuadas com ações do PSE",
            "numerador": com_acao,
            "denominador": len(escolas),
            "valor": round(100 * com_acao / total, 2),
            "meta": 80.0,
        },
        "PSE_2": {
            "codigo": "PSE-2",
            "nome": "% escolas com ações prioritárias",
            "numerador": com_prioritaria,
            "denominador": len(escolas),
            "valor": round(100 * com_prioritaria / total, 2),
            "meta": 51.0,
        },
        "acoes_14": [
            {"codigo": c, "nome": n, "prioritaria": p} for c, n, p, _ in ACOES_PSE
        ],
    }


def detalhe_por_escola(ini, fim) -> list[dict]:
    return atividades_por_escola(ini, fim)
