"""SISVAN — Estado nutricional + marcadores de consumo alimentar.

IMC = peso / altura² — classificação por faixa etária (MS/SISVAN).
"""
from __future__ import annotations
from app.db.connection import query


def _classifica_imc_adulto(imc: float) -> str:
    if imc < 18.5: return "Baixo peso"
    if imc < 25:   return "Eutrofia"
    if imc < 30:   return "Sobrepeso"
    if imc < 35:   return "Obesidade I"
    if imc < 40:   return "Obesidade II"
    return "Obesidade III"


def perfil_nutricional(ini: str, fim: str) -> dict:
    """IMC distribuído por faixa etária, com classificação SISVAN."""
    linhas = query("""
        SELECT DISTINCT ON (fai.co_fat_cidadao_pec)
            fai.co_fat_cidadao_pec, fai.nu_peso, fai.nu_altura,
            c.co_dim_sexo, tn.dt_registro AS dt_nascimento
        FROM tb_fat_atendimento_individual fai
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
        LEFT JOIN tb_fat_cidadao_pec c  ON c.co_seq_fat_cidadao_pec = fai.co_fat_cidadao_pec
        LEFT JOIN tb_dim_tempo tn ON tn.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
          AND fai.nu_peso IS NOT NULL AND fai.nu_altura IS NOT NULL
          AND fai.nu_peso > 1 AND fai.nu_altura > 40
          AND fai.co_fat_cidadao_pec IS NOT NULL
        ORDER BY fai.co_fat_cidadao_pec, t.dt_registro DESC
    """, {"ini": ini, "fim": fim})

    from datetime import date
    hoje = date.today()
    faixas = {"crianca_5-": 0, "escolar_5_19": 0, "adulto_20_59": 0, "idoso_60+": 0}
    class_adulto: dict[str, int] = {}
    obes_5_19 = 0; total_5_19 = 0
    obes_adulto = 0; total_adulto = 0

    for r in linhas:
        peso = float(r["nu_peso"]); alt_cm = float(r["nu_altura"])
        if alt_cm <= 0 or peso <= 0: continue
        alt_m = alt_cm / 100
        imc = round(peso / (alt_m * alt_m), 1)

        dn = r.get("dt_nascimento")
        if not dn: continue
        idade = hoje.year - dn.year
        if (hoje.month, hoje.day) < (dn.month, dn.day): idade -= 1
        if idade < 0 or idade > 115: continue

        if idade < 5: faixas["crianca_5-"] += 1
        elif idade < 20:
            faixas["escolar_5_19"] += 1; total_5_19 += 1
            if imc >= 30: obes_5_19 += 1
        elif idade < 60:
            faixas["adulto_20_59"] += 1
            c = _classifica_imc_adulto(imc)
            class_adulto[c] = class_adulto.get(c, 0) + 1
            total_adulto += 1
            if imc >= 30: obes_adulto += 1
        else:
            faixas["idoso_60+"] += 1
            c = _classifica_imc_adulto(imc)
            class_adulto[c] = class_adulto.get(c, 0) + 1

    return {
        "total_avaliados": len(linhas),
        "por_faixa": faixas,
        "classificacao_adulto": class_adulto,
        "obesidade": {
            "escolar_5_19":  {"n": obes_5_19,   "total": total_5_19,   "pct": round(100 * obes_5_19 / total_5_19, 2) if total_5_19 else 0},
            "adulto_20_59":  {"n": obes_adulto, "total": total_adulto, "pct": round(100 * obes_adulto / total_adulto, 2) if total_adulto else 0},
        },
    }


def obesidade_detalhe(ini: str, fim: str, faixa: str = "adulto") -> list[dict]:
    """Lista pacientes com IMC >= 30 no período (última medição)."""
    linhas = query("""
        WITH ult AS (
            SELECT DISTINCT ON (fai.co_fat_cidadao_pec)
                fai.co_fat_cidadao_pec, fai.nu_peso, fai.nu_altura,
                t.dt_registro AS dt_medicao
            FROM tb_fat_atendimento_individual fai
            JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
            WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
              AND fai.nu_peso > 1 AND fai.nu_altura > 40
              AND fai.co_fat_cidadao_pec IS NOT NULL
            ORDER BY fai.co_fat_cidadao_pec, t.dt_registro DESC
        )
        SELECT
            ult.co_fat_cidadao_pec AS id,
            c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
            c.nu_telefone_celular AS telefone,
            tn.dt_registro AS dt_nascimento,
            eq.no_equipe, eq.nu_ine,
            us.no_unidade_saude, us.nu_cnes,
            ult.nu_peso AS peso, ult.nu_altura AS altura,
            ult.dt_medicao,
            ROUND((ult.nu_peso / POWER(ult.nu_altura / 100.0, 2))::numeric, 1) AS imc
        FROM ult
        LEFT JOIN tb_fat_cidadao_pec c  ON c.co_seq_fat_cidadao_pec = ult.co_fat_cidadao_pec
        LEFT JOIN tb_dim_tempo      tn ON tn.co_seq_dim_tempo      = c.co_dim_tempo_nascimento
        LEFT JOIN tb_dim_equipe     eq ON eq.co_seq_dim_equipe     = c.co_dim_equipe_vinc
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
        WHERE (ult.nu_peso / POWER(ult.nu_altura / 100.0, 2)) >= 30
        ORDER BY imc DESC
        LIMIT 500
    """, {"ini": ini, "fim": fim})
    return linhas


def consumo_alimentar_resumo(ini: str, fim: str) -> dict:
    r = query("""
        SELECT
            COUNT(*) AS total_fichas,
            COUNT(DISTINCT nu_cns) AS cidadaos_avaliados
        FROM tb_fat_marca_consumo_alimnt m
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = m.co_dim_tempo
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
    """, {"ini": ini, "fim": fim})
    return r[0] if r else {}
