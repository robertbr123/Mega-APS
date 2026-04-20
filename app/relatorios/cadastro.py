"""Análise de cadastro — qualidade, duplicidades, inconsistências."""
from __future__ import annotations
from app.db.connection import query


def resumo() -> dict:
    r = query("""
        SELECT
          COUNT(*)                                              AS total,
          COUNT(*) FILTER (WHERE nu_cpf_cidadao IS NOT NULL)    AS com_cpf,
          COUNT(*) FILTER (WHERE nu_cns IS NOT NULL)            AS com_cns,
          COUNT(*) FILTER (WHERE st_faleceu = 1)                AS falecidos,
          COUNT(*) FILTER (WHERE co_dim_equipe_vinc IS NOT NULL
                             AND co_dim_equipe_vinc > 1)        AS com_equipe,
          COUNT(*) FILTER (WHERE co_dim_equipe_vinc IS NULL
                              OR co_dim_equipe_vinc = 1)        AS sem_equipe
        FROM tb_fat_cidadao_pec
        WHERE COALESCE(st_deletar, 0) = 0
    """)
    return r[0] if r else {}


def duplicidades(tipo: str = "cpf", busca: str = "", page: int = 1, page_size: int = 50) -> dict:
    """Duplicidades expandidas: uma linha por cidadão duplicado.

    Tipos:
      - cpf       — CPFs com mais de um cidadão
      - cns       — CNSs com mais de um cidadão
      - nome_dn   — mesmo nome + mesma data de nascimento
    """
    if tipo == "cpf":
        chave_sql = "c.nu_cpf_cidadao"
        chave_where = "c.nu_cpf_cidadao IS NOT NULL AND LENGTH(TRIM(c.nu_cpf_cidadao)) = 11"
        rotulo = "CPF"
    elif tipo == "cns":
        chave_sql = "TRIM(c.nu_cns)"
        chave_where = "c.nu_cns IS NOT NULL AND LENGTH(TRIM(c.nu_cns)) = 15"
        rotulo = "CNS"
    elif tipo == "nome_dn":
        chave_sql = "UPPER(TRIM(c.no_cidadao)) || '|' || COALESCE(t.dt_registro::text, '')"
        chave_where = "c.no_cidadao IS NOT NULL AND LENGTH(TRIM(c.no_cidadao)) > 3"
        rotulo = "Nome + Data nasc."
    else:
        raise ValueError(f"tipo inválido: {tipo}")

    params: dict = {}
    filtro_busca = ""
    if busca and busca.strip():
        filtro_busca = """ AND (
            UPPER(c.no_cidadao) LIKE UPPER(%(q)s)
         OR c.nu_cpf_cidadao LIKE %(qx)s
         OR TRIM(c.nu_cns) LIKE %(qx)s
        )"""
        params["q"] = f"%{busca.strip()}%"
        params["qx"] = f"%{busca.replace('.', '').replace('-', '').replace(' ', '').strip()}%"

    # CTE: chaves que têm duplicidade
    sql = f"""
    WITH dup_keys AS (
        SELECT {chave_sql} AS chave, COUNT(*) AS n
        FROM tb_fat_cidadao_pec c
        LEFT JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        WHERE COALESCE(c.st_deletar, 0) = 0
          AND {chave_where}
        GROUP BY chave
        HAVING COUNT(*) > 1
    )
    SELECT
        c.co_seq_fat_cidadao_pec AS id,
        {chave_sql} AS chave,
        dk.n AS ocorrencias,
        c.no_cidadao,
        c.no_social_cidadao,
        c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
        t.dt_registro AS dt_nascimento,
        s.ds_sexo,
        us.no_unidade_saude, us.nu_cnes,
        eq.no_equipe, eq.nu_ine,
        c.st_faleceu
    FROM tb_fat_cidadao_pec c
    LEFT JOIN tb_dim_tempo t       ON t.co_seq_dim_tempo         = c.co_dim_tempo_nascimento
    LEFT JOIN tb_dim_sexo  s       ON s.co_seq_dim_sexo          = c.co_dim_sexo
    LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
    LEFT JOIN tb_dim_equipe eq     ON eq.co_seq_dim_equipe       = c.co_dim_equipe_vinc
    JOIN dup_keys dk ON dk.chave = {chave_sql}
    WHERE COALESCE(c.st_deletar, 0) = 0
      AND {chave_where}
      {filtro_busca}
    ORDER BY dk.n DESC, chave, c.no_cidadao
    """

    linhas = query(sql, params)

    # Agrupa chaves para popular o cabeçalho
    grupos: dict[str, dict] = {}
    for l in linhas:
        k = l["chave"]
        if k not in grupos:
            grupos[k] = {"chave": k, "ocorrencias": l["ocorrencias"], "cidadaos": []}
        grupos[k]["cidadaos"].append(l)

    # Paginação no nível do grupo
    grupos_lst = list(grupos.values())
    total_grupos = len(grupos_lst)
    total_cidadaos = sum(len(g["cidadaos"]) for g in grupos_lst)

    page = max(1, page)
    page_size = max(1, min(page_size, 500))
    start = (page - 1) * page_size
    end = start + page_size
    page_grupos = grupos_lst[start:end]

    return {
        "tipo": tipo,
        "rotulo": rotulo,
        "busca": busca,
        "total_grupos": total_grupos,
        "total_cidadaos": total_cidadaos,
        "page": page,
        "page_size": page_size,
        "total_pages": (total_grupos + page_size - 1) // page_size if page_size else 1,
        "grupos": page_grupos,
    }


# Compatibilidade com endpoints antigos
def duplicidades_por_cpf(limite: int = 100) -> list[dict]:
    r = duplicidades("cpf", "", 1, limite)
    return [
        {"cpf": g["chave"], "n": g["ocorrencias"],
         "nomes": " | ".join(c["no_cidadao"] or "?" for c in g["cidadaos"])}
        for g in r["grupos"]
    ]


def duplicidades_por_cns(limite: int = 100) -> list[dict]:
    r = duplicidades("cns", "", 1, limite)
    return [
        {"cns": g["chave"], "n": g["ocorrencias"],
         "nomes": " | ".join(c["no_cidadao"] or "?" for c in g["cidadaos"])}
        for g in r["grupos"]
    ]


def distribuicao_por_equipe() -> list[dict]:
    return query("""
        SELECT e.no_equipe, e.nu_ine,
               COUNT(*) AS qt_cidadaos
        FROM tb_fat_cidadao_pec c
        LEFT JOIN tb_dim_equipe e ON e.co_seq_dim_equipe = c.co_dim_equipe_vinc
        WHERE COALESCE(c.st_deletar, 0) = 0
        GROUP BY e.no_equipe, e.nu_ine
        ORDER BY qt_cidadaos DESC
    """)


def sem_atendimento_ha_mais_de(meses: int = 12, limite: int = 200) -> list[dict]:
    """Cidadãos sem atendimento há X meses — candidatos a busca ativa."""
    return query("""
        WITH ultimo AS (
          SELECT co_fat_cidadao_pec, MAX(t.dt_registro) AS dt_ultimo
          FROM tb_fat_atendimento_individual fai
          JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
          GROUP BY co_fat_cidadao_pec
        )
        SELECT c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS cpf,
               u.dt_ultimo
        FROM tb_fat_cidadao_pec c
        LEFT JOIN ultimo u ON u.co_fat_cidadao_pec = c.co_seq_fat_cidadao_pec
        WHERE COALESCE(c.st_deletar, 0) = 0
          AND COALESCE(c.st_faleceu, 0) = 0
          AND (u.dt_ultimo IS NULL OR u.dt_ultimo < (CURRENT_DATE - (%(meses)s || ' months')::interval))
        ORDER BY u.dt_ultimo NULLS FIRST
        LIMIT %(lim)s
    """, {"meses": meses, "lim": limite})
