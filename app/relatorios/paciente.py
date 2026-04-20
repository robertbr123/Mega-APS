"""Ficha completa do paciente: busca + perfil + histórico."""
from __future__ import annotations

from app.db.connection import query


def buscar(termo: str, limite: int = 30) -> list[dict]:
    """Busca paciente por nome (ILIKE), CNS ou CPF."""
    termo = (termo or "").strip()
    if not termo:
        return []
    return query(
        """
        SELECT c.co_seq_fat_cidadao_pec AS id,
               c.no_cidadao, c.no_social_cidadao,
               c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
               t.dt_registro AS dt_nascimento,
               s.ds_sexo, u.no_unidade_saude, e.no_equipe,
               c.st_faleceu
        FROM tb_fat_cidadao_pec c
        LEFT JOIN tb_dim_tempo t       ON t.co_seq_dim_tempo         = c.co_dim_tempo_nascimento
        LEFT JOIN tb_dim_sexo  s       ON s.co_seq_dim_sexo          = c.co_dim_sexo
        LEFT JOIN tb_dim_unidade_saude u ON u.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
        LEFT JOIN tb_dim_equipe e      ON e.co_seq_dim_equipe        = c.co_dim_equipe_vinc
        WHERE COALESCE(c.st_deletar, 0) = 0
          AND (
                UPPER(c.no_cidadao)       LIKE UPPER(%(t)s)
             OR UPPER(c.no_social_cidadao) LIKE UPPER(%(t)s)
             OR TRIM(c.nu_cns)             = %(x)s
             OR c.nu_cpf_cidadao           = %(x)s
          )
        ORDER BY c.no_cidadao
        LIMIT %(lim)s
        """,
        {"t": f"%{termo}%", "x": termo.replace(".", "").replace("-", "").strip(), "lim": limite},
    )


def perfil(pec_id: int) -> dict | None:
    rows = query(
        """
        SELECT c.co_seq_fat_cidadao_pec AS id,
               c.no_cidadao, c.no_social_cidadao,
               c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
               c.nu_telefone_celular,
               t.dt_registro AS dt_nascimento,
               s.ds_sexo, ig.ds_identidade_genero,
               u.no_unidade_saude, u.nu_cnes,
               e.no_equipe, e.nu_ine,
               c.st_faleceu
        FROM tb_fat_cidadao_pec c
        LEFT JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        LEFT JOIN tb_dim_sexo  s ON s.co_seq_dim_sexo  = c.co_dim_sexo
        LEFT JOIN tb_dim_identidade_genero ig ON ig.co_seq_dim_identidade_genero = c.co_dim_identidade_genero
        LEFT JOIN tb_dim_unidade_saude u ON u.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
        LEFT JOIN tb_dim_equipe e ON e.co_seq_dim_equipe = c.co_dim_equipe_vinc
        WHERE c.co_seq_fat_cidadao_pec = %(id)s
        """,
        {"id": pec_id},
    )
    if not rows:
        return None
    p = rows[0]
    p["atendimentos"]  = _atendimentos(pec_id)
    p["condicoes"]     = _condicoes(pec_id)
    p["exames"]        = _exames(pec_id)
    p["procedimentos"] = _procedimentos(pec_id)
    p["vacinas"]       = _vacinas(pec_id)
    p["visitas"]       = _visitas(pec_id)
    p["gestacao"]      = _gestacao(pec_id)
    return p


def _atendimentos(pec_id: int, limite: int = 50) -> list[dict]:
    return query(
        """
        SELECT t.dt_registro AS data,
               cbo.no_cbo, pf.no_profissional, us.no_unidade_saude,
               fai.nu_idade_gestacional_semanas AS ig_semanas,
               fai.nu_peso, fai.nu_altura
        FROM tb_fat_atendimento_individual fai
        LEFT JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
        LEFT JOIN tb_dim_cbo   cbo ON cbo.co_seq_dim_cbo = fai.co_dim_cbo_1
        LEFT JOIN tb_dim_profissional pf ON pf.co_seq_dim_profissional = fai.co_dim_profissional_1
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = fai.co_dim_unidade_saude_1
        WHERE fai.co_fat_cidadao_pec = %(id)s
        ORDER BY t.dt_registro DESC NULLS LAST
        LIMIT %(lim)s
        """,
        {"id": pec_id, "lim": limite},
    )


def _condicoes(pec_id: int, limite: int = 50) -> list[dict]:
    return query(
        """
        SELECT t.dt_registro AS data,
               ciap.nu_ciap, ciap.no_ciap,
               cid.nu_cid, cid.no_cid,
               sp.ds_situacao_problema
        FROM tb_fat_atd_ind_problemas pr
        LEFT JOIN tb_dim_tempo t     ON t.co_seq_dim_tempo  = pr.co_dim_tempo
        LEFT JOIN tb_dim_ciap  ciap  ON ciap.co_seq_dim_ciap = pr.co_dim_ciap
        LEFT JOIN tb_dim_cid   cid   ON cid.co_seq_dim_cid  = pr.co_dim_cid
        LEFT JOIN tb_dim_situacao_problema sp ON sp.co_seq_dim_situacao = pr.co_dim_situacao_problema
        WHERE pr.co_fat_cidadao_pec = %(id)s
        ORDER BY t.dt_registro DESC NULLS LAST
        LIMIT %(lim)s
        """,
        {"id": pec_id, "lim": limite},
    )


def _exames(pec_id: int, limite: int = 50) -> list[dict]:
    return query(
        """
        SELECT p.co_proced, p.ds_proced,
               e.dt_solicitacao, e.dt_realizacao, e.dt_resultado,
               e.nu_resultado_valor
        FROM tb_fat_atd_ind_exames e
        LEFT JOIN tb_dim_procedimento p ON p.co_seq_dim_procedimento = e.co_dim_procedimento
        WHERE e.co_fat_cidadao_pec = %(id)s
        ORDER BY COALESCE(e.dt_resultado, e.dt_realizacao, e.dt_solicitacao) DESC NULLS LAST
        LIMIT %(lim)s
        """,
        {"id": pec_id, "lim": limite},
    )


def _procedimentos(pec_id: int, limite: int = 50) -> list[dict]:
    return query(
        """
        SELECT t.dt_registro AS data, p.co_proced, p.ds_proced
        FROM tb_fat_atd_ind_procedimentos pr
        LEFT JOIN tb_dim_procedimento p ON p.co_seq_dim_procedimento = COALESCE(pr.co_dim_procedimento_avaliado, pr.co_dim_procedimento_solicitado)
        LEFT JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = pr.co_dim_tempo
        WHERE pr.co_fat_cidadao_pec = %(id)s
        ORDER BY t.dt_registro DESC NULLS LAST
        LIMIT %(lim)s
        """,
        {"id": pec_id, "lim": limite},
    )


def _vacinas(pec_id: int, limite: int = 50) -> list[dict]:
    return query(
        """
        SELECT t.dt_registro AS data,
               v.ds_filtro_imunobiologico AS vacina,
               v.ds_filtro_dose_imunobiologico AS dose,
               v.ds_filtro_estrategia_vacinacao AS estrategia
        FROM tb_fat_vacinacao v
        LEFT JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = v.co_dim_tempo
        WHERE v.co_fat_cidadao_pec = %(id)s
        ORDER BY t.dt_registro DESC NULLS LAST
        LIMIT %(lim)s
        """,
        {"id": pec_id, "lim": limite},
    )


def _visitas(pec_id: int, limite: int = 30) -> list[dict]:
    return query(
        """
        SELECT t.dt_registro AS data, pf.no_profissional, vd.nu_micro_area
        FROM tb_fat_visita_domiciliar vd
        LEFT JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = vd.co_dim_tempo
        LEFT JOIN tb_dim_profissional pf ON pf.co_seq_dim_profissional = vd.co_dim_profissional
        WHERE vd.co_fat_cidadao_pec = %(id)s
        ORDER BY t.dt_registro DESC NULLS LAST
        LIMIT %(lim)s
        """,
        {"id": pec_id, "lim": limite},
    )


def _gestacao(pec_id: int) -> list[dict]:
    return query(
        """
        SELECT dt_inicio_gestacao, dt_inicio_puerperio, dt_fim_puerperio,
               dt_fai_dum, dt_ultima_fai_pre_natal,
               nu_idade_gestacional,
               st_solicitacao_vdrl, st_avaliacao_vdrl,
               dt_fao_ultimo AS ultima_odonto
        FROM tb_fat_rel_op_gestante
        WHERE co_fat_cidadao_pec = %(id)s
        ORDER BY dt_inicio_gestacao DESC
        """,
        {"id": pec_id},
    )
