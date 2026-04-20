"""Encaminhamentos para especialidades e rede de atenção."""
from __future__ import annotations
from app.db.connection import query


def resumo(ini: str, fim: str) -> dict:
    r = query("""
        SELECT COUNT(*) AS total,
               COUNT(DISTINCT e.co_fat_cidadao_pec) AS cidadaos,
               COUNT(DISTINCT e.co_dim_especialidade) AS especialidades
        FROM tb_fat_atd_ind_encaminhamentos e
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = e.co_dim_tempo
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
    """, {"ini": ini, "fim": fim})
    return r[0] if r else {}


def por_especialidade(ini: str, fim: str) -> list[dict]:
    return query("""
        SELECT
            esp.ds_especialidade AS especialidade,
            COUNT(*) AS total,
            COUNT(DISTINCT e.co_fat_cidadao_pec) AS pacientes
        FROM tb_fat_atd_ind_encaminhamentos e
        JOIN tb_dim_especialidade esp ON esp.co_seq_dim_especialidade = e.co_dim_especialidade
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = e.co_dim_tempo
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
        GROUP BY esp.ds_especialidade
        ORDER BY total DESC
    """, {"ini": ini, "fim": fim})


def lista_encaminhamentos(ini: str, fim: str, especialidade: str | None = None, limite: int = 500) -> list[dict]:
    filtro = ""
    params = {"ini": ini, "fim": fim, "lim": limite}
    if especialidade:
        filtro = "AND UPPER(esp.ds_especialidade) LIKE UPPER(%(esp)s)"
        params["esp"] = f"%{especialidade}%"
    return query(f"""
        SELECT
            e.co_fat_cidadao_pec AS id,
            c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
            c.nu_telefone_celular AS telefone,
            tn.dt_registro AS dt_nascimento,
            eq.no_equipe, eq.nu_ine,
            us.no_unidade_saude, us.nu_cnes,
            esp.ds_especialidade AS especialidade,
            t.dt_registro AS dt_encaminhamento,
            (CURRENT_DATE - t.dt_registro) AS dias_espera
        FROM tb_fat_atd_ind_encaminhamentos e
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = e.co_dim_tempo
        LEFT JOIN tb_dim_especialidade esp ON esp.co_seq_dim_especialidade = e.co_dim_especialidade
        LEFT JOIN tb_fat_cidadao_pec c  ON c.co_seq_fat_cidadao_pec = e.co_fat_cidadao_pec
        LEFT JOIN tb_dim_tempo      tn ON tn.co_seq_dim_tempo      = c.co_dim_tempo_nascimento
        LEFT JOIN tb_dim_equipe     eq ON eq.co_seq_dim_equipe     = c.co_dim_equipe_vinc
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
          {filtro}
        ORDER BY t.dt_registro DESC
        LIMIT %(lim)s
    """, params)
