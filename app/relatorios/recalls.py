"""Recalls — pacientes que vão precisar de ação em breve.

Cada recall devolve lista nominal para busca ativa preventiva.
"""
from __future__ import annotations
from app.db.connection import query


def criancas_prestes_12m(janela_dias: int = 30) -> list[dict]:
    """Crianças que completam 12 meses nos próximos N dias sem esquema em dia."""
    return query("""
        SELECT
            c.co_seq_fat_cidadao_pec AS id,
            c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
            c.nu_telefone_celular AS telefone,
            tn.dt_registro AS dt_nascimento,
            (tn.dt_registro + INTERVAL '12 months')::date AS dt_alvo,
            ((tn.dt_registro + INTERVAL '12 months')::date - CURRENT_DATE) AS dias_ate_alvo,
            eq.no_equipe, eq.nu_ine,
            us.no_unidade_saude, us.nu_cnes,
            COALESCE(rc.st_vacina_em_dia, 0) AS vacina_em_dia
        FROM tb_fat_cidadao_pec c
        JOIN tb_dim_tempo tn ON tn.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        LEFT JOIN tb_dim_equipe eq ON eq.co_seq_dim_equipe = c.co_dim_equipe_vinc
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
        LEFT JOIN tb_fat_rel_op_crianca rc ON rc.co_fat_cidadao_pec = c.co_seq_fat_cidadao_pec
        WHERE COALESCE(c.st_faleceu, 0) = 0
          AND (tn.dt_registro + INTERVAL '12 months')::date BETWEEN CURRENT_DATE AND (CURRENT_DATE + (%(dias)s || ' days')::interval)::date
          AND COALESCE(rc.st_vacina_em_dia, 0) <> 1
        ORDER BY dt_alvo
        LIMIT 500
    """, {"dias": janela_dias})


def gestantes_sem_prenatal_urgente(semanas_max: int = 16) -> list[dict]:
    """Gestantes com >12 semanas ainda sem 1ª consulta registrada."""
    return query("""
        WITH gest AS (
            SELECT g.co_fat_cidadao_pec, MIN(g.dt_inicio_gestacao) AS dt_inicio
            FROM tb_fat_rel_op_gestante g
            WHERE g.dt_inicio_puerperio IS NULL
            GROUP BY g.co_fat_cidadao_pec
        ),
        com_fai AS (
            SELECT DISTINCT co_fat_cidadao_pec FROM tb_fat_atendimento_individual
            WHERE nu_idade_gestacional_semanas IS NOT NULL
        )
        SELECT
            c.co_seq_fat_cidadao_pec AS id,
            c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
            c.nu_telefone_celular AS telefone,
            tn.dt_registro AS dt_nascimento,
            gest.dt_inicio AS dt_inicio_gestacao,
            ((CURRENT_DATE - gest.dt_inicio) / 7) AS semanas_atual,
            eq.no_equipe, eq.nu_ine,
            us.no_unidade_saude, us.nu_cnes
        FROM gest
        JOIN tb_fat_cidadao_pec c ON c.co_seq_fat_cidadao_pec = gest.co_fat_cidadao_pec
        LEFT JOIN tb_dim_tempo tn ON tn.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        LEFT JOIN tb_dim_equipe eq ON eq.co_seq_dim_equipe = c.co_dim_equipe_vinc
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
        WHERE gest.co_fat_cidadao_pec NOT IN (SELECT co_fat_cidadao_pec FROM com_fai)
          AND (CURRENT_DATE - gest.dt_inicio) / 7 BETWEEN 0 AND %(sem_max)s
        ORDER BY semanas_atual DESC
        LIMIT 500
    """, {"sem_max": semanas_max})


def has_prestes_vencer(janela_dias: int = 30) -> list[dict]:
    """Hipertensos cuja última consulta está perto de completar 6 meses."""
    return query("""
        WITH hip AS (
            SELECT DISTINCT co_fat_cidadao_pec FROM tb_fat_rel_op_risco_cardio
            WHERE dt_hiprtnsao_arterial_fci_sim IS NOT NULL OR dt_hipertensao_arterial_fai IS NOT NULL
        ),
        ult AS (
            SELECT fai.co_fat_cidadao_pec, MAX(t.dt_registro) AS dt_ultima
            FROM tb_fat_atendimento_individual fai
            JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
            GROUP BY fai.co_fat_cidadao_pec
        )
        SELECT
            c.co_seq_fat_cidadao_pec AS id,
            c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
            c.nu_telefone_celular AS telefone,
            tn.dt_registro AS dt_nascimento,
            ult.dt_ultima,
            ((ult.dt_ultima + INTERVAL '6 months')::date - CURRENT_DATE) AS dias_ate_vencer,
            eq.no_equipe, eq.nu_ine,
            us.no_unidade_saude, us.nu_cnes
        FROM hip
        JOIN tb_fat_cidadao_pec c ON c.co_seq_fat_cidadao_pec = hip.co_fat_cidadao_pec
        JOIN ult ON ult.co_fat_cidadao_pec = hip.co_fat_cidadao_pec
        LEFT JOIN tb_dim_tempo tn ON tn.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        LEFT JOIN tb_dim_equipe eq ON eq.co_seq_dim_equipe = c.co_dim_equipe_vinc
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
        WHERE ((ult.dt_ultima + INTERVAL '6 months')::date - CURRENT_DATE) BETWEEN 0 AND %(dias)s
        ORDER BY dias_ate_vencer
        LIMIT 500
    """, {"dias": janela_dias})


def dm_hba1c_prestes_vencer(janela_dias: int = 30) -> list[dict]:
    """Diabéticos cuja HbA1c está perto de completar 6 meses."""
    return query("""
        WITH dm AS (
            SELECT DISTINCT co_fat_cidadao_pec FROM tb_fat_rel_op_risco_cardio
            WHERE dt_diabetes_fci_sim IS NOT NULL OR dt_diabetes_fai IS NOT NULL
        ),
        hb AS (
            SELECT e.co_fat_cidadao_pec, MAX(COALESCE(e.dt_solicitacao, e.dt_realizacao)) AS dt_exame
            FROM tb_fat_atd_ind_exames e
            JOIN tb_dim_procedimento p ON p.co_seq_dim_procedimento = e.co_dim_procedimento
            WHERE UPPER(p.ds_proced) LIKE '%%GLICAD%%' OR UPPER(p.ds_proced) LIKE '%%HBA1C%%'
            GROUP BY e.co_fat_cidadao_pec
        )
        SELECT
            c.co_seq_fat_cidadao_pec AS id,
            c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
            c.nu_telefone_celular AS telefone,
            tn.dt_registro AS dt_nascimento,
            hb.dt_exame,
            ((hb.dt_exame + INTERVAL '6 months')::date - CURRENT_DATE) AS dias_ate_vencer,
            eq.no_equipe, eq.nu_ine,
            us.no_unidade_saude, us.nu_cnes
        FROM dm
        JOIN tb_fat_cidadao_pec c ON c.co_seq_fat_cidadao_pec = dm.co_fat_cidadao_pec
        JOIN hb ON hb.co_fat_cidadao_pec = dm.co_fat_cidadao_pec
        LEFT JOIN tb_dim_tempo tn ON tn.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        LEFT JOIN tb_dim_equipe eq ON eq.co_seq_dim_equipe = c.co_dim_equipe_vinc
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
        WHERE ((hb.dt_exame + INTERVAL '6 months')::date - CURRENT_DATE) BETWEEN 0 AND %(dias)s
        ORDER BY dias_ate_vencer
        LIMIT 500
    """, {"dias": janela_dias})


def resumo() -> dict:
    return {
        "criancas_12m":          len(criancas_prestes_12m()),
        "gestantes_sem_prenatal":len(gestantes_sem_prenatal_urgente()),
        "has_vencer":            len(has_prestes_vencer()),
        "dm_hba1c_vencer":       len(dm_hba1c_prestes_vencer()),
    }
