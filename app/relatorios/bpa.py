"""Relatórios BPA — produção por profissional / procedimento / unidade."""
from __future__ import annotations
from app.db.connection import query


SQL_PRODUCAO_PROFISSIONAL = """
SELECT
    pf.no_profissional,
    cbo.nu_cbo,
    cbo.no_cbo,
    us.no_unidade_saude,
    COUNT(DISTINCT fai.co_seq_fat_atd_ind) AS qt_atendimentos,
    COUNT(DISTINCT fai.co_fat_cidadao_pec) AS qt_cidadaos
FROM tb_fat_atendimento_individual fai
JOIN tb_dim_tempo        t  ON t.co_seq_dim_tempo         = fai.co_dim_tempo
JOIN tb_dim_profissional pf ON pf.co_seq_dim_profissional = fai.co_dim_profissional_1
JOIN tb_dim_cbo          cbo ON cbo.co_seq_dim_cbo         = fai.co_dim_cbo_1
LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = fai.co_dim_unidade_saude_1
WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
GROUP BY pf.no_profissional, cbo.nu_cbo, cbo.no_cbo, us.no_unidade_saude
ORDER BY qt_atendimentos DESC
"""

SQL_PRODUCAO_PROCEDIMENTO = """
SELECT
    p.co_proced,
    p.ds_proced,
    COUNT(*) AS qt_total,
    COUNT(DISTINCT pr.co_fat_cidadao_pec) AS qt_cidadaos
FROM tb_fat_atd_ind_procedimentos pr
JOIN tb_dim_procedimento p ON p.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
JOIN tb_dim_tempo t        ON t.co_seq_dim_tempo         = pr.co_dim_tempo
WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
GROUP BY p.co_proced, p.ds_proced
ORDER BY qt_total DESC
LIMIT 200
"""

SQL_PRODUCAO_UNIDADE = """
WITH tempos AS (
    SELECT co_seq_dim_tempo FROM tb_dim_tempo
    WHERE dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
),
fai_por_us AS (
    SELECT co_dim_unidade_saude_1 AS us, COUNT(*) AS n
    FROM tb_fat_atendimento_individual
    WHERE co_dim_tempo IN (SELECT co_seq_dim_tempo FROM tempos)
    GROUP BY co_dim_unidade_saude_1
),
fao_por_us AS (
    SELECT co_dim_unidade_saude_1 AS us, COUNT(*) AS n
    FROM tb_fat_atendimento_odonto
    WHERE co_dim_tempo IN (SELECT co_seq_dim_tempo FROM tempos)
    GROUP BY co_dim_unidade_saude_1
),
fvd_por_us AS (
    SELECT co_dim_unidade_saude AS us, COUNT(*) AS n
    FROM tb_fat_visita_domiciliar
    WHERE co_dim_tempo IN (SELECT co_seq_dim_tempo FROM tempos)
    GROUP BY co_dim_unidade_saude
)
SELECT us.no_unidade_saude, us.nu_cnes,
       COALESCE(fai.n, 0) AS fai,
       COALESCE(fao.n, 0) AS fao,
       COALESCE(fvd.n, 0) AS fvd
FROM tb_dim_unidade_saude us
LEFT JOIN fai_por_us fai ON fai.us = us.co_seq_dim_unidade_saude
LEFT JOIN fao_por_us fao ON fao.us = us.co_seq_dim_unidade_saude
LEFT JOIN fvd_por_us fvd ON fvd.us = us.co_seq_dim_unidade_saude
WHERE us.st_registro_valido = 1
  AND (COALESCE(fai.n,0) + COALESCE(fao.n,0) + COALESCE(fvd.n,0)) > 0
ORDER BY fai DESC
"""


def producao_por_profissional(ini, fim):
    return query(SQL_PRODUCAO_PROFISSIONAL, {"ini": ini, "fim": fim})


def producao_por_procedimento(ini, fim):
    return query(SQL_PRODUCAO_PROCEDIMENTO, {"ini": ini, "fim": fim})


def producao_por_unidade(ini, fim):
    return query(SQL_PRODUCAO_UNIDADE, {"ini": ini, "fim": fim})
