"""Território: ACS, microáreas e famílias."""
from __future__ import annotations

from app.db.connection import query


def acs_por_equipe() -> list[dict]:
    """Lista ACS com volume de visitas por microárea."""
    return query("""
        SELECT
            pf.no_profissional AS acs,
            cbo.no_cbo,
            eq.no_equipe,
            eq.nu_ine,
            us.no_unidade_saude,
            COUNT(*) AS qt_visitas,
            COUNT(DISTINCT vd.co_fat_cidadao_pec) AS cidadaos,
            MAX(t.dt_registro) AS ultima_visita
        FROM tb_fat_visita_domiciliar vd
        JOIN tb_dim_tempo        t   ON t.co_seq_dim_tempo         = vd.co_dim_tempo
        JOIN tb_dim_profissional pf  ON pf.co_seq_dim_profissional = vd.co_dim_profissional
        JOIN tb_dim_cbo          cbo ON cbo.co_seq_dim_cbo         = vd.co_dim_cbo
        LEFT JOIN tb_dim_equipe  eq  ON eq.co_seq_dim_equipe       = vd.co_dim_equipe
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = vd.co_dim_unidade_saude
        WHERE cbo.nu_cbo LIKE '5151%%'  -- CBO ACS
          AND t.dt_registro >= (CURRENT_DATE - INTERVAL '12 months')
        GROUP BY pf.no_profissional, cbo.no_cbo, eq.no_equipe, eq.nu_ine, us.no_unidade_saude
        ORDER BY qt_visitas DESC
    """)


def microareas_por_equipe(ine: str | None = None) -> list[dict]:
    sql = """
        SELECT
            eq.no_equipe, eq.nu_ine,
            vd.nu_micro_area AS microarea,
            COUNT(DISTINCT vd.co_fat_cidadao_pec) AS cidadaos_visitados,
            COUNT(*) AS qt_visitas,
            MAX(t.dt_registro) AS ultima_visita
        FROM tb_fat_visita_domiciliar vd
        JOIN tb_dim_tempo        t   ON t.co_seq_dim_tempo = vd.co_dim_tempo
        LEFT JOIN tb_dim_equipe  eq  ON eq.co_seq_dim_equipe = vd.co_dim_equipe
        WHERE t.dt_registro >= (CURRENT_DATE - INTERVAL '12 months')
          AND vd.nu_micro_area IS NOT NULL
          {ine_filter}
        GROUP BY eq.no_equipe, eq.nu_ine, vd.nu_micro_area
        ORDER BY eq.no_equipe, vd.nu_micro_area
    """
    if ine:
        sql = sql.format(ine_filter="AND eq.nu_ine = %(ine)s")
        return query(sql, {"ine": ine})
    return query(sql.format(ine_filter=""))


def familias(equipe_ine: str | None = None, microarea: str | None = None, limite: int = 300) -> list[dict]:
    """Famílias cadastradas — agrega via tb_fat_cad_dom_familia + tb_fat_cad_domiciliar."""
    sql = """
        SELECT
            f.co_seq_fat_cad_dom_familia AS id,
            f.nu_micro_area AS microarea,
            f.qt_membro_familiar AS integrantes,
            f.dt_inicio_residencia,
            eq.no_equipe, eq.nu_ine,
            us.no_unidade_saude,
            t.dt_registro AS ultima_atualizacao,
            d.nu_latitude, d.nu_longitude,
            rb.ds_tipo_renda_familiar AS renda_familiar
        FROM tb_fat_cad_dom_familia f
        LEFT JOIN tb_fat_cad_domiciliar d ON d.co_seq_fat_cad_domiciliar = f.co_fat_cad_domiciliar
        LEFT JOIN tb_dim_tempo t      ON t.co_seq_dim_tempo = f.co_dim_tempo
        LEFT JOIN tb_dim_equipe eq    ON eq.co_seq_dim_equipe = f.co_dim_equipe
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = f.co_dim_unidade_saude
        LEFT JOIN tb_dim_tipo_renda_familiar rb ON rb.co_seq_dim_tipo_renda_familiar = f.co_dim_tipo_renda_familiar
        WHERE COALESCE(f.st_recusa_cadastro, 0) = 0
          {filtros}
        ORDER BY t.dt_registro DESC NULLS LAST
        LIMIT %(lim)s
    """
    filtros = []
    params = {"lim": limite}
    if equipe_ine:
        filtros.append("AND eq.nu_ine = %(ine)s")
        params["ine"] = equipe_ine
    if microarea:
        filtros.append("AND f.nu_micro_area = %(ma)s")
        params["ma"] = microarea
    return query(sql.format(filtros=" ".join(filtros)), params)


def visitas_geo(
    ini: str, fim: str,
    equipe_ine: str | None = None,
    microarea: str | None = None,
    acs: str | None = None,
    cnes: str | None = None,
    limite: int = 3000,
) -> list[dict]:
    """Visitas com geolocalização — alimenta o mapa."""
    filtros = []
    params = {"ini": ini, "fim": fim, "lim": limite}
    if equipe_ine:
        filtros.append("AND eq.nu_ine = %(ine)s")
        params["ine"] = equipe_ine
    if microarea:
        filtros.append("AND vd.nu_micro_area = %(ma)s")
        params["ma"] = microarea
    if acs:
        filtros.append("AND pf.no_profissional ILIKE %(acs)s")
        params["acs"] = f"%{acs}%"
    if cnes:
        filtros.append("AND us.nu_cnes = %(cnes)s")
        params["cnes"] = cnes

    return query(f"""
        SELECT
            vd.nu_latitude  AS lat,
            vd.nu_longitude AS lon,
            t.dt_registro   AS data,
            pf.no_profissional AS acs,
            cbo.no_cbo,
            vd.nu_micro_area AS microarea,
            eq.no_equipe, eq.nu_ine,
            us.no_unidade_saude, us.nu_cnes,
            c.co_seq_fat_cidadao_pec AS cidadao_id,
            c.no_cidadao,
            c.nu_cns
        FROM tb_fat_visita_domiciliar vd
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = vd.co_dim_tempo
        LEFT JOIN tb_dim_profissional pf ON pf.co_seq_dim_profissional = vd.co_dim_profissional
        LEFT JOIN tb_dim_cbo cbo         ON cbo.co_seq_dim_cbo         = vd.co_dim_cbo
        LEFT JOIN tb_dim_equipe eq       ON eq.co_seq_dim_equipe       = vd.co_dim_equipe
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = vd.co_dim_unidade_saude
        LEFT JOIN tb_fat_cidadao_pec c   ON c.co_seq_fat_cidadao_pec   = vd.co_fat_cidadao_pec
        WHERE vd.nu_latitude IS NOT NULL
          AND vd.nu_longitude IS NOT NULL
          AND t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
          {' '.join(filtros)}
        ORDER BY t.dt_registro DESC
        LIMIT %(lim)s
    """, params)


def lista_ubs_periodo(ini: str, fim: str) -> list[dict]:
    """Lista de UBS com visitas georreferenciadas no período."""
    return query("""
        SELECT
            us.nu_cnes, us.no_unidade_saude,
            COUNT(*) AS qt_visitas,
            COUNT(DISTINCT pf.co_seq_dim_profissional) AS qt_acs
        FROM tb_fat_visita_domiciliar vd
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = vd.co_dim_tempo
        JOIN tb_dim_profissional pf ON pf.co_seq_dim_profissional = vd.co_dim_profissional
        JOIN tb_dim_cbo cbo ON cbo.co_seq_dim_cbo = vd.co_dim_cbo
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = vd.co_dim_unidade_saude
        WHERE cbo.nu_cbo LIKE '5151%%'
          AND vd.nu_latitude IS NOT NULL
          AND t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
        GROUP BY us.nu_cnes, us.no_unidade_saude
        ORDER BY qt_visitas DESC
    """, {"ini": ini, "fim": fim})


def lista_acs_periodo(ini: str, fim: str, cnes: str | None = None) -> list[dict]:
    """Lista de ACS que tiveram visitas com GPS no período (p/ filtro)."""
    params = {"ini": ini, "fim": fim}
    filtro_ubs = ""
    if cnes:
        filtro_ubs = "AND us.nu_cnes = %(cnes)s"
        params["cnes"] = cnes
    return query(f"""
        SELECT DISTINCT pf.no_profissional AS acs,
               eq.no_equipe, eq.nu_ine,
               us.no_unidade_saude, us.nu_cnes,
               COUNT(*) AS qt
        FROM tb_fat_visita_domiciliar vd
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = vd.co_dim_tempo
        JOIN tb_dim_profissional pf ON pf.co_seq_dim_profissional = vd.co_dim_profissional
        JOIN tb_dim_cbo cbo ON cbo.co_seq_dim_cbo = vd.co_dim_cbo
        LEFT JOIN tb_dim_equipe eq ON eq.co_seq_dim_equipe = vd.co_dim_equipe
        LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = vd.co_dim_unidade_saude
        WHERE cbo.nu_cbo LIKE '5151%%'
          AND vd.nu_latitude IS NOT NULL
          AND t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
          {filtro_ubs}
        GROUP BY pf.no_profissional, eq.no_equipe, eq.nu_ine, us.no_unidade_saude, us.nu_cnes
        ORDER BY qt DESC
    """, params)


def resumo_territorio() -> dict:
    r = query("""
      SELECT COUNT(*) AS total_familias FROM tb_fat_cad_dom_familia
    """)
    total_fam = r[0]["total_familias"] if r else 0
    r = query("""
      SELECT COUNT(DISTINCT vd.nu_micro_area) AS total_microareas
      FROM tb_fat_visita_domiciliar vd WHERE nu_micro_area IS NOT NULL
    """)
    total_micro = r[0]["total_microareas"] if r else 0
    r = query("""
      SELECT COUNT(DISTINCT pf.no_profissional) AS total_acs
      FROM tb_fat_visita_domiciliar vd
      JOIN tb_dim_profissional pf ON pf.co_seq_dim_profissional = vd.co_dim_profissional
      JOIN tb_dim_cbo cbo ON cbo.co_seq_dim_cbo = vd.co_dim_cbo
      WHERE cbo.nu_cbo LIKE '5151%%'
        AND vd.co_dim_tempo IN (SELECT co_seq_dim_tempo FROM tb_dim_tempo WHERE dt_registro >= CURRENT_DATE - INTERVAL '6 months')
    """)
    total_acs = r[0]["total_acs"] if r else 0
    return {
        "total_familias": total_fam,
        "total_microareas": total_micro,
        "total_acs_ativos": total_acs,
    }
