"""Metadados: listas de UBS, equipes, CBOs etc para preencher dropdowns."""
from __future__ import annotations

from app.db.connection import query


def ubs_com_equipes() -> list[dict]:
    """Lista UBS (CNES + nome) com suas equipes (INE + nome).

    Relação derivada dos atendimentos individuais (fonte operacional mais
    confiável que tb_lotacao, que pode ter vínculos históricos).
    """
    linhas = query("""
        SELECT DISTINCT
            us.nu_cnes, us.no_unidade_saude,
            eq.nu_ine,  eq.no_equipe
        FROM tb_fat_atendimento_individual fai
        JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = fai.co_dim_unidade_saude_1
        JOIN tb_dim_equipe        eq ON eq.co_seq_dim_equipe        = fai.co_dim_equipe_1
        WHERE us.nu_cnes IS NOT NULL
          AND eq.nu_ine  IS NOT NULL
          AND us.no_unidade_saude NOT LIKE '-%%'
          AND eq.no_equipe NOT LIKE '-%%'
          AND us.nu_cnes <> '-'
          AND eq.nu_ine  <> '-'
    """)

    # Também incorporo vínculos via cidadão (captura equipes sem atendimento)
    linhas += query("""
        SELECT DISTINCT
            us.nu_cnes, us.no_unidade_saude,
            eq.nu_ine,  eq.no_equipe
        FROM tb_fat_cidadao_pec c
        JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
        JOIN tb_dim_equipe        eq ON eq.co_seq_dim_equipe        = c.co_dim_equipe_vinc
        WHERE us.nu_cnes IS NOT NULL
          AND eq.nu_ine  IS NOT NULL
          AND us.no_unidade_saude NOT LIKE '-%%'
          AND eq.no_equipe NOT LIKE '-%%'
          AND us.nu_cnes <> '-'
          AND eq.nu_ine  <> '-'
    """)

    # Agrupar UBS → equipes (dedup)
    by_ubs: dict[str, dict] = {}
    for r in linhas:
        k = r["nu_cnes"]
        if k not in by_ubs:
            by_ubs[k] = {
                "nu_cnes": k,
                "no_unidade_saude": r["no_unidade_saude"],
                "equipes": [],
                "_ines": set(),
            }
        ine = r["nu_ine"]
        if ine not in by_ubs[k]["_ines"]:
            by_ubs[k]["_ines"].add(ine)
            by_ubs[k]["equipes"].append({"nu_ine": ine, "no_equipe": r["no_equipe"]})

    out = []
    for v in by_ubs.values():
        v["equipes"].sort(key=lambda e: e["no_equipe"] or "")
        v.pop("_ines")
        out.append(v)
    out.sort(key=lambda u: u["no_unidade_saude"] or "")
    return out
