"""Alertas e resumo de pendências para o dashboard."""
from __future__ import annotations

from app.db.connection import query


def alertas_criticos() -> list[dict]:
    """Alertas críticos sumarizados em uma tela só."""
    out: list[dict] = []

    # 1. Gestantes sem nenhum atendimento de pré-natal
    r = query("""
        WITH gp AS (
          SELECT co_fat_cidadao_pec
          FROM tb_fat_rel_op_gestante
          WHERE dt_inicio_gestacao <= CURRENT_DATE
            AND (dt_inicio_puerperio IS NULL OR dt_inicio_puerperio > CURRENT_DATE - INTERVAL '40 days')
          GROUP BY co_fat_cidadao_pec
        )
        SELECT COUNT(*) AS total FROM gp
        WHERE co_fat_cidadao_pec NOT IN (
          SELECT DISTINCT co_fat_cidadao_pec FROM tb_fat_atendimento_individual
          WHERE nu_idade_gestacional_semanas IS NOT NULL
        )
    """)
    out.append({
        "chave": "gest_sem_prenatal",
        "nivel": "critico",
        "titulo": "Gestantes sem consulta de pré-natal",
        "valor": r[0]["total"] if r else 0,
        "acao": "Ver lista de busca ativa em ISF-01/C3",
        "link": "/indicador/ISF-01",
    })

    # 2. Hipertensos sem consulta há mais de 12 meses
    r = query("""
        WITH hip AS (
          SELECT DISTINCT co_fat_cidadao_pec FROM tb_fat_rel_op_risco_cardio
          WHERE dt_hiprtnsao_arterial_fci_sim IS NOT NULL OR dt_hipertensao_arterial_fai IS NOT NULL
        ),
        u AS (SELECT co_fat_cidadao_pec, MAX(t.dt_registro) AS dt_ultima
              FROM tb_fat_atendimento_individual fai
              JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
              GROUP BY co_fat_cidadao_pec)
        SELECT COUNT(*) AS total FROM hip
        LEFT JOIN u USING (co_fat_cidadao_pec)
        WHERE u.dt_ultima IS NULL OR u.dt_ultima < CURRENT_DATE - INTERVAL '12 months'
    """)
    out.append({
        "chave": "has_sem_consulta_12m",
        "nivel": "alto",
        "titulo": "Hipertensos sem consulta há +12 meses",
        "valor": r[0]["total"] if r else 0,
        "acao": "Busca ativa via indicador C5/ISF-06",
        "link": "/indicador/ISF-06",
    })

    # 3. Diabéticos sem HbA1c há mais de 12 meses
    r = query("""
        WITH dm AS (
          SELECT DISTINCT co_fat_cidadao_pec FROM tb_fat_rel_op_risco_cardio
          WHERE dt_diabetes_fci_sim IS NOT NULL OR dt_diabetes_fai IS NOT NULL
        ),
        hb AS (SELECT co_fat_cidadao_pec, MAX(COALESCE(e.dt_solicitacao, e.dt_realizacao)) AS dt
              FROM tb_fat_atd_ind_exames e
              JOIN tb_dim_procedimento p ON p.co_seq_dim_procedimento = e.co_dim_procedimento
              WHERE UPPER(p.ds_proced) LIKE '%%GLICAD%%' OR UPPER(p.ds_proced) LIKE '%%HBA1C%%'
              GROUP BY co_fat_cidadao_pec)
        SELECT COUNT(*) AS total FROM dm
        LEFT JOIN hb USING (co_fat_cidadao_pec)
        WHERE hb.dt IS NULL OR hb.dt < CURRENT_DATE - INTERVAL '12 months'
    """)
    out.append({
        "chave": "dm_sem_hba1c_12m",
        "nivel": "alto",
        "titulo": "Diabéticos sem HbA1c há +12 meses",
        "valor": r[0]["total"] if r else 0,
        "acao": "Busca ativa via indicador ISF-07",
        "link": "/indicador/ISF-07",
    })

    # 4. Crianças sem vacinação em dia
    r = query("""
        SELECT COUNT(*) AS total
        FROM tb_fat_rel_op_crianca
        WHERE COALESCE(st_vacina_em_dia, 0) <> 1
    """)
    out.append({
        "chave": "criancas_sem_vacina",
        "nivel": "alto",
        "titulo": "Crianças com vacinação atrasada",
        "valor": r[0]["total"] if r else 0,
        "acao": "Agendar busca ativa",
        "link": "/indicador/ISF-04",
    })

    # 5. Cadastros desatualizados
    r = query("""
        WITH el AS (
          SELECT co_seq_fat_cidadao_pec AS id FROM tb_fat_cidadao_pec
          WHERE COALESCE(st_deletar,0)=0 AND COALESCE(st_faleceu,0)=0
        ),
        fci AS (SELECT co_fat_cidadao_pec, MAX(t.dt_registro) AS dt
                FROM tb_fat_cad_individual fci
                JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fci.co_dim_tempo
                GROUP BY co_fat_cidadao_pec)
        SELECT COUNT(*) AS total FROM el
        LEFT JOIN fci ON fci.co_fat_cidadao_pec = el.id
        WHERE fci.dt IS NULL OR fci.dt < CURRENT_DATE - INTERVAL '24 months'
    """)
    out.append({
        "chave": "cadastro_desatualizado",
        "nivel": "medio",
        "titulo": "Cadastros desatualizados (+24 meses)",
        "valor": r[0]["total"] if r else 0,
        "acao": "Atualizar FCI via ACS",
        "link": "/indicador/V3",
    })

    # 6. Escolas PSE sem ação
    r = query("""
        WITH escolas AS (
          SELECT DISTINCT a.co_dim_inep FROM tb_fat_atividade_coletiva a
          WHERE a.co_dim_inep IS NOT NULL
        ),
        com_pse_recente AS (
          SELECT DISTINCT a.co_dim_inep FROM tb_fat_atividade_coletiva a
          JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = a.co_dim_tempo
          WHERE t.dt_registro >= CURRENT_DATE - INTERVAL '6 months'
            AND COALESCE(a.st_pse_educacao, 0) = 1
        )
        SELECT COUNT(*) AS total FROM escolas
        WHERE co_dim_inep NOT IN (SELECT co_dim_inep FROM com_pse_recente)
    """)
    out.append({
        "chave": "pse_sem_acao",
        "nivel": "medio",
        "titulo": "Escolas sem ação PSE nos últimos 6 meses",
        "valor": r[0]["total"] if r else 0,
        "acao": "Pactuar agenda com a escola",
        "link": "/pse",
    })

    return out
