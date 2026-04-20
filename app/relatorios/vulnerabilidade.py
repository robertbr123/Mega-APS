"""Análise de vulnerabilidade territorial — estratificação por microárea/equipe.

Cruzamento: tb_fat_cad_individual (escolaridade, raça, trabalho, benefícios)
          + tb_fat_cad_domiciliar (saneamento, energia, tipo de moradia)
          + tb_fat_cidadao_territorio (microárea/equipe)
"""
from __future__ import annotations
from time import time
from app.db.connection import query

_CACHE: dict[str, tuple[float, object]] = {}
_TTL = 300.0

def _cached(key: str, fn):
    now = time()
    hit = _CACHE.get(key)
    if hit and now - hit[0] < _TTL:
        return hit[1]
    r = fn()
    _CACHE[key] = (now, r)
    return r


def resumo_social() -> dict:
    """Visão geral socioeconômica do município."""
    raca = query("""
        SELECT rc.ds_raca_cor AS raca, COUNT(*) AS n
        FROM tb_fat_cad_individual fci
        LEFT JOIN tb_dim_raca_cor rc ON rc.co_seq_dim_raca_cor = fci.co_dim_raca_cor
        WHERE COALESCE(fci.st_recusa_cadastro, 0) = 0
        GROUP BY rc.ds_raca_cor ORDER BY n DESC
    """)
    escol = query("""
        SELECT esc.ds_dim_tipo_escolaridade AS escolaridade, COUNT(*) AS n
        FROM tb_fat_cad_individual fci
        LEFT JOIN tb_dim_tipo_escolaridade esc ON esc.co_seq_dim_tipo_escolaridade = fci.co_dim_tipo_escolaridade
        WHERE COALESCE(fci.st_recusa_cadastro, 0) = 0
        GROUP BY esc.ds_dim_tipo_escolaridade ORDER BY n DESC
    """)
    agua = query("""
        SELECT aa.ds_tipo_abastecimento_agua AS agua, COUNT(*) AS n
        FROM tb_fat_cad_domiciliar dm
        LEFT JOIN tb_dim_tipo_abastecimento_agua aa ON aa.co_seq_dim_tipo_abastec_agua = dm.co_dim_tipo_abastecimento_agua
        WHERE COALESCE(dm.st_recusa_cadastro, 0) = 0
        GROUP BY aa.ds_tipo_abastecimento_agua ORDER BY n DESC
    """)
    lixo = query("""
        SELECT dl.ds_tipo_destino_lixo AS destino, COUNT(*) AS n
        FROM tb_fat_cad_domiciliar dm
        LEFT JOIN tb_dim_tipo_destino_lixo dl ON dl.co_seq_dim_tipo_destino_lixo = dm.co_dim_tipo_destino_lixo
        WHERE COALESCE(dm.st_recusa_cadastro, 0) = 0
        GROUP BY dl.ds_tipo_destino_lixo ORDER BY n DESC
    """)
    esgoto = query("""
        SELECT esc.ds_tipo_escoamento_sanitario AS esgoto, COUNT(*) AS n
        FROM tb_fat_cad_domiciliar dm
        LEFT JOIN tb_dim_tipo_escoamento_sanitar esc ON esc.co_seq_dim_tipo_escoamento_snt = dm.co_dim_tipo_escoamento_sanitar
        WHERE COALESCE(dm.st_recusa_cadastro, 0) = 0
        GROUP BY esc.ds_tipo_escoamento_sanitario ORDER BY n DESC
    """)
    return {
        "raca_cor": raca,
        "escolaridade": escol,
        "abastecimento_agua": agua,
        "destino_lixo": lixo,
        "esgoto": esgoto,
    }


def vulnerabilidade_por_microarea() -> list[dict]:
    """Score de vulnerabilidade por microárea:
       - % sem água tratada
       - % sem esgoto
       - % sem energia
       - % com lixo não coletado
    """
    return _cached("vu_ma", lambda: query("""
        WITH dom AS (
            SELECT
                f.nu_micro_area AS microarea,
                eq.no_equipe, eq.nu_ine,
                us.no_unidade_saude, us.nu_cnes,
                COUNT(*) AS total_domicilios,
                SUM(CASE WHEN aa.ds_tipo_abastecimento_agua NOT ILIKE '%%rede%%'
                         OR aa.ds_tipo_abastecimento_agua IS NULL THEN 1 ELSE 0 END) AS sem_agua_rede,
                SUM(CASE WHEN esc.ds_tipo_escoamento_sanitario NOT ILIKE '%%rede%%'
                         OR esc.ds_tipo_escoamento_sanitario IS NULL THEN 1 ELSE 0 END) AS sem_esgoto_rede,
                SUM(CASE WHEN COALESCE(dm.st_disp_energia, 0) = 0 THEN 1 ELSE 0 END) AS sem_energia,
                SUM(CASE WHEN dl.ds_tipo_destino_lixo NOT ILIKE '%%coletado%%'
                         OR dl.ds_tipo_destino_lixo IS NULL THEN 1 ELSE 0 END) AS lixo_nao_coletado
            FROM tb_fat_cad_dom_familia f
            LEFT JOIN tb_fat_cad_domiciliar dm ON dm.co_seq_fat_cad_domiciliar = f.co_fat_cad_domiciliar
            LEFT JOIN tb_dim_equipe eq ON eq.co_seq_dim_equipe = f.co_dim_equipe
            LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = f.co_dim_unidade_saude
            LEFT JOIN tb_dim_tipo_abastecimento_agua aa ON aa.co_seq_dim_tipo_abastec_agua = dm.co_dim_tipo_abastecimento_agua
            LEFT JOIN tb_dim_tipo_escoamento_sanitar esc ON esc.co_seq_dim_tipo_escoamento_snt = dm.co_dim_tipo_escoamento_sanitar
            LEFT JOIN tb_dim_tipo_destino_lixo dl ON dl.co_seq_dim_tipo_destino_lixo = dm.co_dim_tipo_destino_lixo
            WHERE COALESCE(f.st_recusa_cadastro, 0) = 0
              AND f.nu_micro_area IS NOT NULL
            GROUP BY f.nu_micro_area, eq.no_equipe, eq.nu_ine, us.no_unidade_saude, us.nu_cnes
        )
        SELECT dom.*,
               ROUND(100.0 * sem_agua_rede     / NULLIF(total_domicilios, 0), 1) AS pct_sem_agua,
               ROUND(100.0 * sem_esgoto_rede   / NULLIF(total_domicilios, 0), 1) AS pct_sem_esgoto,
               ROUND(100.0 * sem_energia       / NULLIF(total_domicilios, 0), 1) AS pct_sem_energia,
               ROUND(100.0 * lixo_nao_coletado / NULLIF(total_domicilios, 0), 1) AS pct_lixo_ruim,
               ROUND((
                  100.0 * sem_agua_rede     +
                  100.0 * sem_esgoto_rede   +
                  100.0 * sem_energia       +
                  100.0 * lixo_nao_coletado
               ) / (4 * NULLIF(total_domicilios, 0)), 1) AS score_vulnerabilidade
        FROM dom
        WHERE total_domicilios >= 5
        ORDER BY score_vulnerabilidade DESC NULLS LAST
        LIMIT 500
    """))
