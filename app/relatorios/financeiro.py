"""Simulador de repasse financeiro do Componente Qualidade / Previne Brasil.

Valores de referência da Portaria GM/MS 7.639/2025 (SIAPS). São aproximados
e servem para orientar gestão — o valor real depende do PAB, IED e
parâmetros por equipe publicados pelo MS.
"""
from __future__ import annotations


# Valor base por EQUIPE por quadrimestre segundo desempenho (aproximação MS)
VALOR_POR_EQUIPE_QUADRIMESTRE = {
    "OTIMO": 44_000,    # >= 80% metas atingidas
    "BOM":   32_000,    # 50-79%
    "REGULAR": 20_000,  # 20-49%
    "SUFICIENTE": 12_000,
    "INSUFICIENTE": 0,
}


def classificar(pct_metas_atingidas: float) -> str:
    if pct_metas_atingidas >= 80: return "OTIMO"
    if pct_metas_atingidas >= 50: return "BOM"
    if pct_metas_atingidas >= 20: return "REGULAR"
    if pct_metas_atingidas > 0:   return "SUFICIENTE"
    return "INSUFICIENTE"


def simular(indicadores: list[dict], n_equipes: int, populacao: int) -> dict:
    """Simula quanto o município receberia nesse quadrimestre."""
    ativos = [i for i in indicadores if "numerador" in i and i.get("denominador", 0) > 0]
    total = len(ativos)
    atingidas = sum(1 for i in ativos if i.get("atingiu_meta"))
    pct_atingidas = round(100 * atingidas / total, 2) if total else 0

    classificacao = classificar(pct_atingidas)
    por_equipe = VALOR_POR_EQUIPE_QUADRIMESTRE[classificacao]
    total_qualidade = por_equipe * n_equipes

    # PAB fixo por capita (aproximação: R$ 23/hab/ano = R$ 7,67/quadrimestre)
    pab_fixo = round(populacao * 23 / 3)

    # Vínculo Territorial: aproximação R$ 2,50/hab vinculado/quadrimestre
    vinculo = round(populacao * 2.50)

    # Per-capita transitório (hoje temporário) — usa PAB
    total_geral = total_qualidade + pab_fixo + vinculo

    # Por indicador — quanto cada pendência "custa"
    valor_por_indicador = (total_qualidade / total) if total else 0
    por_indicador = []
    for i in ativos:
        gap_pp = max(0, (i.get("meta", 0) - i.get("valor", 0)))
        por_indicador.append({
            "codigo": i.get("codigo"),
            "nome": i.get("nome"),
            "valor_atual": i.get("valor"),
            "meta": i.get("meta"),
            "gap_pp": round(gap_pp, 2),
            "atingiu": i.get("atingiu_meta"),
            "impacto_estimado": round(valor_por_indicador) if not i.get("atingiu_meta") else 0,
        })
    por_indicador.sort(key=lambda x: -x["impacto_estimado"])

    return {
        "classificacao": classificacao,
        "metas_atingidas": atingidas,
        "total_indicadores": total,
        "pct_atingidas": pct_atingidas,
        "equipes": n_equipes,
        "populacao": populacao,
        "repasse_por_equipe": por_equipe,
        "total_qualidade": total_qualidade,
        "pab_fixo_quadrimestre": pab_fixo,
        "vinculo_territorial": vinculo,
        "total_quadrimestre": total_geral,
        "total_anual_estimado": total_geral * 3,
        "impacto_por_indicador": por_indicador,
    }
