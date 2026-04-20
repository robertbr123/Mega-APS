"""Bolsa Família — cruzamento com condicionalidades de saúde.

Condicionalidades oficiais (Decreto 11.016/2022, Programa Bolsa Família):
- Crianças 0-6: vacinação em dia + antropometria semestral
- Gestantes: pré-natal (6 consultas mínimas)
- Cada situação não cumprida = risco de perda do benefício.
"""
from __future__ import annotations
from time import time
from app.db.connection import query

# Cache 5 min — as queries pesadas não mudam entre trocas de página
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


def resumo() -> dict:
    # Beneficiários únicos (a tabela tem 1 linha por documento, então agrupo por nome)
    r = query("SELECT COUNT(DISTINCT no_cidadao) AS total FROM tb_cidadao_bolsa_familia")
    total = r[0]["total"] if r else 0

    # Com vínculo PEC (via CPF ou CNS)
    identificados = query("""
        SELECT COUNT(DISTINCT c.co_seq_fat_cidadao_pec) AS n
        FROM tb_fat_cidadao_pec c
        WHERE EXISTS (
            SELECT 1 FROM tb_cidadao_bolsa_familia bf
            WHERE (bf.tp_documento = 'CPF' AND bf.nu_documento = c.nu_cpf_cidadao)
               OR (bf.tp_documento = 'CNS' AND bf.nu_documento = TRIM(c.nu_cns))
        )
    """)[0]["n"]

    return {
        "total_beneficiarios": total,
        "identificados_pec": identificados,
        "pct_identificados": round(100 * identificados / total, 2) if total else 0,
    }


def _sql_pec_bf() -> str:
    """CTE que resolve cidadão PEC ↔ Bolsa Família via CPF/CNS."""
    return """
        SELECT DISTINCT c.co_seq_fat_cidadao_pec AS id,
               c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
               c.nu_telefone_celular AS telefone,
               tn.dt_registro AS dt_nascimento,
               c.st_faleceu,
               us.no_unidade_saude, us.nu_cnes,
               eq.no_equipe, eq.nu_ine
        FROM tb_fat_cidadao_pec c
        LEFT JOIN tb_dim_tempo        tn ON tn.co_seq_dim_tempo      = c.co_dim_tempo_nascimento
        LEFT JOIN tb_dim_equipe       eq ON eq.co_seq_dim_equipe     = c.co_dim_equipe_vinc
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
        WHERE COALESCE(c.st_deletar, 0) = 0
          AND EXISTS (
              SELECT 1 FROM tb_cidadao_bolsa_familia bf
              WHERE (bf.tp_documento = 'CPF' AND bf.nu_documento = c.nu_cpf_cidadao)
                 OR (bf.tp_documento = 'CNS' AND bf.nu_documento = TRIM(c.nu_cns))
          )
    """


def gestantes_bf_condicionalidade() -> list[dict]:
    """Gestantes BF × acompanhamento pré-natal — candidatas a perda do benefício."""
    return _cached("gest_bf", lambda: query(f"""
        WITH bf AS ({_sql_pec_bf()}),
        gest AS (
            SELECT DISTINCT g.co_fat_cidadao_pec,
                   MIN(g.dt_inicio_gestacao) AS dt_inicio,
                   MAX(g.dt_inicio_puerperio)::date AS dt_puerperio
            FROM tb_fat_rel_op_gestante g
            WHERE g.dt_inicio_puerperio IS NULL OR g.dt_inicio_puerperio > CURRENT_DATE - INTERVAL '60 days'
            GROUP BY g.co_fat_cidadao_pec
        ),
        fai_prenatal AS (
            SELECT fai.co_fat_cidadao_pec, COUNT(DISTINCT t.dt_registro) AS qt
            FROM tb_fat_atendimento_individual fai
            JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
            JOIN tb_dim_cbo cbo ON cbo.co_seq_dim_cbo = fai.co_dim_cbo_1
            JOIN gest g ON g.co_fat_cidadao_pec = fai.co_fat_cidadao_pec
            WHERE t.dt_registro >= g.dt_inicio
              AND (fai.nu_idade_gestacional_semanas IS NOT NULL
                   OR cbo.nu_cbo LIKE '2251%%' OR cbo.nu_cbo LIKE '2235%%')
            GROUP BY fai.co_fat_cidadao_pec
        )
        SELECT bf.*, gest.dt_inicio, gest.dt_puerperio,
               COALESCE(fp.qt, 0) AS qt_consultas,
               (COALESCE(fp.qt, 0) >= 6) AS condicionalidade_ok
        FROM bf
        JOIN gest ON gest.co_fat_cidadao_pec = bf.id
        LEFT JOIN fai_prenatal fp ON fp.co_fat_cidadao_pec = bf.id
        ORDER BY qt_consultas ASC, bf.no_cidadao
    """))


def criancas_bf_condicionalidade() -> list[dict]:
    """Crianças 0-6 anos beneficiárias BF × vacinação + antropometria."""
    return _cached("cri_bf", lambda: query(f"""
        WITH bf AS ({_sql_pec_bf()}),
        criancas AS (
            SELECT *,
                   EXTRACT(YEAR FROM AGE(CURRENT_DATE, dt_nascimento)) AS idade_anos
            FROM bf
            WHERE dt_nascimento IS NOT NULL
              AND dt_nascimento > (CURRENT_DATE - INTERVAL '7 years')
        ),
        antrop AS (
            -- Antropometria nos últimos 6 meses
            SELECT DISTINCT fai.co_fat_cidadao_pec
            FROM tb_fat_atendimento_individual fai
            JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
            WHERE fai.nu_peso IS NOT NULL AND fai.nu_altura IS NOT NULL
              AND t.dt_registro >= CURRENT_DATE - INTERVAL '6 months'
        )
        SELECT c.*,
               COALESCE(rc.st_vacina_em_dia, 0) AS vacina_ok,
               (c.id IN (SELECT co_fat_cidadao_pec FROM antrop)) AS antropometria_ok,
               (COALESCE(rc.st_vacina_em_dia, 0) = 1
                AND c.id IN (SELECT co_fat_cidadao_pec FROM antrop)) AS condicionalidade_ok
        FROM criancas c
        LEFT JOIN tb_fat_rel_op_crianca rc ON rc.co_fat_cidadao_pec = c.id
        ORDER BY c.no_cidadao
    """))


def resumo_condicionalidades() -> dict:
    gest = gestantes_bf_condicionalidade()
    cri = criancas_bf_condicionalidade()
    return {
        "gestantes": {
            "total": len(gest),
            "ok": sum(1 for g in gest if g.get("condicionalidade_ok")),
            "pendentes": sum(1 for g in gest if not g.get("condicionalidade_ok")),
        },
        "criancas_0_6": {
            "total": len(cri),
            "ok": sum(1 for c in cri if c.get("condicionalidade_ok")),
            "sem_vacina": sum(1 for c in cri if not c.get("vacina_ok")),
            "sem_antropometria": sum(1 for c in cri if not c.get("antropometria_ok")),
        },
    }


def familias_risco(limite: int = 500) -> list[dict]:
    """Beneficiários que provavelmente perderão o benefício (condicionalidade não cumprida)."""
    out = []
    for g in gestantes_bf_condicionalidade():
        if not g.get("condicionalidade_ok"):
            out.append({**g, "tipo": "gestante", "motivo": f"Pré-natal: {g.get('qt_consultas', 0)}/6"})
    for c in criancas_bf_condicionalidade():
        motivos = []
        if not c.get("vacina_ok"): motivos.append("vacina atrasada")
        if not c.get("antropometria_ok"): motivos.append("sem antropometria 6m")
        if motivos:
            out.append({**c, "tipo": "crianca", "motivo": " · ".join(motivos)})
    out.sort(key=lambda x: x.get("no_cidadao") or "")
    return out[:limite]
