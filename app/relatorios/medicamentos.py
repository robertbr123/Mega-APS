"""Módulo Medicamentos — análise de prescrições do PEC."""
from __future__ import annotations
from app.db.connection import query


def resumo(ini: str, fim: str) -> dict:
    r = query("""
        SELECT
            COUNT(*) AS total_prescricoes,
            COUNT(DISTINCT m.co_fat_cidadao_pec) AS cidadaos_atendidos,
            COUNT(*) FILTER (WHERE COALESCE(m.st_uso_continuo, 0) = 1) AS uso_continuo,
            COUNT(DISTINCT m.co_dim_catmat) AS medicamentos_distintos
        FROM tb_fat_atd_ind_medicamentos m
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = m.co_dim_tempo
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
    """, {"ini": ini, "fim": fim})
    return r[0] if r else {}


def top_medicamentos(ini: str, fim: str, limite: int = 30) -> list[dict]:
    return query("""
        SELECT
            cat.no_principio_ativo AS principio_ativo,
            cat.ds_concentracao    AS concentracao,
            COUNT(*)               AS qt_prescricoes,
            COUNT(DISTINCT m.co_fat_cidadao_pec) AS pacientes
        FROM tb_fat_atd_ind_medicamentos m
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = m.co_dim_tempo
        JOIN tb_dim_catmat cat ON cat.co_seq_dim_catmat = m.co_dim_catmat
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
        GROUP BY cat.no_principio_ativo, cat.ds_concentracao
        ORDER BY qt_prescricoes DESC
        LIMIT %(lim)s
    """, {"ini": ini, "fim": fim, "lim": limite})


def polifarmacia(ini: str, fim: str, min_meds: int = 5, limite: int = 500) -> list[dict]:
    """Pacientes com 5+ medicamentos ativos (uso contínuo) — risco de interações."""
    return query("""
        WITH ativos AS (
            SELECT m.co_fat_cidadao_pec,
                   COUNT(DISTINCT m.co_dim_catmat) AS qt_meds,
                   STRING_AGG(DISTINCT cat.no_principio_ativo, ', ' ORDER BY cat.no_principio_ativo) AS lista
            FROM tb_fat_atd_ind_medicamentos m
            JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = m.co_dim_tempo
            JOIN tb_dim_catmat cat ON cat.co_seq_dim_catmat = m.co_dim_catmat
            WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
              AND COALESCE(m.st_uso_continuo, 0) = 1
            GROUP BY m.co_fat_cidadao_pec
            HAVING COUNT(DISTINCT m.co_dim_catmat) >= %(min)s
        )
        SELECT
            a.co_fat_cidadao_pec AS id,
            c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
            c.nu_telefone_celular AS telefone,
            tn.dt_registro AS dt_nascimento,
            eq.no_equipe, eq.nu_ine,
            us.no_unidade_saude, us.nu_cnes,
            a.qt_meds, a.lista AS medicamentos
        FROM ativos a
        LEFT JOIN tb_fat_cidadao_pec c  ON c.co_seq_fat_cidadao_pec = a.co_fat_cidadao_pec
        LEFT JOIN tb_dim_tempo       tn ON tn.co_seq_dim_tempo      = c.co_dim_tempo_nascimento
        LEFT JOIN tb_dim_equipe      eq ON eq.co_seq_dim_equipe     = c.co_dim_equipe_vinc
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
        ORDER BY a.qt_meds DESC
        LIMIT %(lim)s
    """, {"ini": ini, "fim": fim, "min": min_meds, "lim": limite})


def prescritor(ini: str, fim: str) -> list[dict]:
    return query("""
        SELECT
            pf.no_profissional,
            cbo.no_cbo,
            us.no_unidade_saude,
            COUNT(*) AS qt_prescricoes,
            COUNT(DISTINCT m.co_fat_cidadao_pec) AS pacientes,
            COUNT(DISTINCT m.co_dim_catmat) AS medicamentos_distintos
        FROM tb_fat_atd_ind_medicamentos m
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = m.co_dim_tempo
        LEFT JOIN tb_dim_profissional pf ON pf.co_seq_dim_profissional = m.co_dim_profissional_1
        LEFT JOIN tb_dim_cbo cbo         ON cbo.co_seq_dim_cbo         = m.co_dim_cbo_1
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = m.co_dim_unidade_saude_1
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
        GROUP BY pf.no_profissional, cbo.no_cbo, us.no_unidade_saude
        ORDER BY qt_prescricoes DESC
        LIMIT 100
    """, {"ini": ini, "fim": fim})
