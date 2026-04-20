"""Painel do Idoso — IVCF-20 + acompanhamento + fragilidade."""
from __future__ import annotations
from app.db.connection import query


def resumo() -> dict:
    total_idosos = query("""
        SELECT COUNT(*) AS n FROM tb_fat_cidadao_pec c
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        WHERE COALESCE(c.st_faleceu, 0) = 0
          AND (t.dt_registro + INTERVAL '60 years')::date <= CURRENT_DATE
    """)[0]["n"]

    ivcf = query("""
        SELECT
            COUNT(*) AS total_avaliados,
            AVG(nu_resultado)::numeric(10,1) AS media_ivcf,
            COUNT(*) FILTER (WHERE nu_resultado >= 15) AS alta_vulnerab,
            COUNT(*) FILTER (WHERE nu_resultado BETWEEN 7 AND 14) AS moderada,
            COUNT(*) FILTER (WHERE nu_resultado < 7)  AS baixa
        FROM tb_fat_ivcf
    """)[0]

    acomp = query("SELECT COUNT(*) AS n FROM tb_fat_op_acompanhamento_idosa")[0]["n"]

    return {
        "total_idosos_60plus": total_idosos,
        "ivcf_avaliados": ivcf["total_avaliados"],
        "ivcf_media": float(ivcf["media_ivcf"] or 0),
        "ivcf_alta_vulnerab": ivcf["alta_vulnerab"],
        "ivcf_moderada": ivcf["moderada"],
        "ivcf_baixa": ivcf["baixa"],
        "em_acompanhamento": acomp,
        "pct_cobertura_ivcf": round(100 * (ivcf["total_avaliados"] or 0) / total_idosos, 2) if total_idosos else 0,
    }


def idosos_fragilidade(limite: int = 500) -> list[dict]:
    """Idosos com IVCF-20 alto (≥ 15) — prioridade clínica."""
    return query("""
        WITH ult AS (
            SELECT DISTINCT ON (co_fat_cidadao_pec)
                co_fat_cidadao_pec, nu_resultado,
                st_sg_idade, st_sg_percepcao_saude, st_sg_avd_basica,
                st_sg_cognicao, st_sg_humor, st_sg_cap_aerobica_muscular
            FROM tb_fat_ivcf
            ORDER BY co_fat_cidadao_pec, co_seq_fat_ivcf DESC
        )
        SELECT
            ult.co_fat_cidadao_pec AS id,
            c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
            c.nu_telefone_celular AS telefone,
            tn.dt_registro AS dt_nascimento,
            eq.no_equipe, eq.nu_ine,
            us.no_unidade_saude, us.nu_cnes,
            ult.nu_resultado AS ivcf,
            (CASE
                WHEN ult.nu_resultado >= 15 THEN 'Alta vulnerabilidade'
                WHEN ult.nu_resultado >= 7  THEN 'Moderada'
                ELSE 'Baixa'
             END) AS classificacao,
            ARRAY_REMOVE(ARRAY[
                CASE WHEN ult.st_sg_avd_basica = 1 THEN 'Dependência AVD básica' END,
                CASE WHEN ult.st_sg_cognicao = 1 THEN 'Alteração cognitiva' END,
                CASE WHEN ult.st_sg_humor = 1 THEN 'Risco depressão' END,
                CASE WHEN ult.st_sg_cap_aerobica_muscular = 1 THEN 'Perda funcional' END,
                CASE WHEN ult.st_sg_percepcao_saude = 1 THEN 'Percepção ruim de saúde' END
            ], NULL) AS sinais
        FROM ult
        LEFT JOIN tb_fat_cidadao_pec c  ON c.co_seq_fat_cidadao_pec = ult.co_fat_cidadao_pec
        LEFT JOIN tb_dim_tempo      tn ON tn.co_seq_dim_tempo      = c.co_dim_tempo_nascimento
        LEFT JOIN tb_dim_equipe     eq ON eq.co_seq_dim_equipe     = c.co_dim_equipe_vinc
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
        ORDER BY ult.nu_resultado DESC
        LIMIT %(lim)s
    """, {"lim": limite})
