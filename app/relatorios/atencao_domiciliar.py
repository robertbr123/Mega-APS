"""Atenção Domiciliar (AD) — pacientes acamados/domiciliados em acompanhamento.

Modalidades (Portaria GM/MS 825/2016):
  AD1 — cuidado continuado, estáveis, pela eSF/eAP
  AD2 — complexidade média, pela EMAD
  AD3 — alta complexidade, pela EMAD + EMAP
"""
from __future__ import annotations
from app.db.connection import query


def resumo() -> dict:
    r = query("""
        SELECT
            COUNT(*)                                      AS total_atendimentos,
            COUNT(DISTINCT ad.nu_cns)                     AS pacientes_distintos,
            COUNT(*) FILTER (WHERE ad.st_condic_acamado = 1)       AS acamados,
            COUNT(*) FILTER (WHERE ad.st_condic_domiciliado = 1)   AS domiciliados,
            COUNT(*) FILTER (WHERE ad.st_condic_ulceras_feridas=1) AS com_feridas,
            COUNT(*) FILTER (WHERE ad.st_condic_uso_sonda_nasogastri=1) AS com_sonda
        FROM tb_fat_atendimento_domiciliar ad
    """)[0]

    # distribuição por modalidade
    mod = query("""
        SELECT m.ds_modalidade_ad AS modalidade, COUNT(*) AS n
        FROM tb_fat_atendimento_domiciliar ad
        LEFT JOIN tb_dim_modalidade_ad m ON m.co_seq_dim_modalidade_ad = ad.co_dim_modalidade_ad
        GROUP BY m.ds_modalidade_ad
        ORDER BY n DESC
    """)
    r["por_modalidade"] = mod
    return r


def pacientes(limite: int = 500) -> list[dict]:
    return query("""
        WITH ult AS (
            SELECT DISTINCT ON (TRIM(ad.nu_cns))
                TRIM(ad.nu_cns) AS cns,
                ad.dt_nascimento,
                m.ds_modalidade_ad AS modalidade,
                t.dt_registro AS dt_ultimo,
                pf.no_profissional,
                us.no_unidade_saude, us.nu_cnes,
                eq.no_equipe, eq.nu_ine,
                ad.st_condic_acamado, ad.st_condic_domiciliado,
                ad.st_condic_ulceras_feridas, ad.st_condic_uso_sonda_nasogastri,
                ad.st_condic_acompanham_nutricion
            FROM tb_fat_atendimento_domiciliar ad
            JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = ad.co_dim_tempo
            LEFT JOIN tb_dim_modalidade_ad m ON m.co_seq_dim_modalidade_ad = ad.co_dim_modalidade_ad
            LEFT JOIN tb_dim_profissional pf ON pf.co_seq_dim_profissional = ad.co_dim_profissional_1
            LEFT JOIN tb_dim_equipe eq ON eq.co_seq_dim_equipe = ad.co_dim_equipe_1
            LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = ad.co_dim_unidade_saude_1
            WHERE ad.nu_cns IS NOT NULL
            ORDER BY TRIM(ad.nu_cns), t.dt_registro DESC
        )
        SELECT
            c.co_seq_fat_cidadao_pec AS id,
            c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
            c.nu_telefone_celular AS telefone,
            ult.*
        FROM ult
        LEFT JOIN tb_fat_cidadao_pec c ON TRIM(c.nu_cns) = ult.cns
        ORDER BY ult.dt_ultimo DESC
        LIMIT %(lim)s
    """, {"lim": limite})
