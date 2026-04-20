"""Bloco C — Componente Qualidade eSF/eAP (C1-C7) — SIAPS 2025.

Referência: Nota Técnica SAPS/MS (mai/2025) — Componente Qualidade da APS
(Portaria GM/MS 7.639/2025). Os indicadores C4, C5, C6 e C7 usam sistema de
PONTUAÇÃO: cada pessoa elegível recebe de 0 a 100 pontos conforme ações
realizadas. O percentual final é (Σ pontos obtidos) / (100 × nº elegíveis).

C1, C2, C3 continuam binários (sim/não) — pessoa atingiu ou não.
"""
from __future__ import annotations
from app.db.connection import query
from app.indicadores.base import IndicadorBase, ResultadoIndicador


def _pac_detalhe_cols() -> str:
    return """
    gp.co_fat_cidadao_pec AS id,
    c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
    c.nu_telefone_celular AS telefone,
    tn.dt_registro AS dt_nascimento,
    eq.no_equipe, eq.nu_ine,
    us.no_unidade_saude, us.nu_cnes
    """


PAC_JOINS = """
LEFT JOIN tb_fat_cidadao_pec  c  ON c.co_seq_fat_cidadao_pec = gp.co_fat_cidadao_pec
LEFT JOIN tb_dim_tempo        tn ON tn.co_seq_dim_tempo      = c.co_dim_tempo_nascimento
LEFT JOIN tb_dim_equipe       eq ON eq.co_seq_dim_equipe     = c.co_dim_equipe_vinc
LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
"""


# CTEs compartilhadas: consulta (FAI), PA (nu_pressao_sistolica), peso+altura
# (nu_peso / nu_altura) e visitas ACS por pessoa. Usadas pelo scoring C4-C7.
_CTE_ACOES = """
fai_acoes AS (
    SELECT fai.co_fat_cidadao_pec,
           MAX(t.dt_registro) FILTER (
               WHERE t.dt_registro >= (%(fim)s::date - INTERVAL '6 months')::date
                 AND t.dt_registro <= %(fim)s::date) AS dt_fai_6m,
           MAX(t.dt_registro) FILTER (
               WHERE COALESCE(fai.nu_pressao_sistolica, 0) > 0
                 AND t.dt_registro >= (%(fim)s::date - INTERVAL '6 months')::date
                 AND t.dt_registro <= %(fim)s::date) AS dt_pa_6m,
           COUNT(*) FILTER (
               WHERE COALESCE(fai.nu_peso, 0) > 0 AND COALESCE(fai.nu_altura, 0) > 0
                 AND t.dt_registro >= (%(fim)s::date - INTERVAL '12 months')::date
                 AND t.dt_registro <= %(fim)s::date) AS qt_pa_al_12m,
           COUNT(*) FILTER (
               WHERE t.dt_registro >= (%(fim)s::date - INTERVAL '12 months')::date
                 AND t.dt_registro <= %(fim)s::date) AS qt_fai_12m
    FROM tb_fat_atendimento_individual fai
    JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
    GROUP BY fai.co_fat_cidadao_pec
),
vd_acoes AS (
    SELECT v.co_fat_cidadao_pec,
           COUNT(*) FILTER (
               WHERE t.dt_registro >= (%(fim)s::date - INTERVAL '12 months')::date
                 AND t.dt_registro <= %(fim)s::date) AS qt_vd_12m
    FROM tb_fat_visita_domiciliar v
    JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = v.co_dim_tempo
    GROUP BY v.co_fat_cidadao_pec
)
"""


class _BaseQualidade(IndicadorBase):
    componente = "QUALIDADE"
    bloco = "C"

    def _params(self):
        ini, fim = self.periodo
        return {"ini": ini, "fim": fim}

    def _calc(self, sql_resumo: str, params: dict | None = None) -> ResultadoIndicador:
        p = self._params()
        if params: p.update(params)
        rows = query(sql_resumo, p)
        row = rows[0] if rows else {"denominador": 0, "numerador": 0}
        return ResultadoIndicador(
            codigo=self.codigo, nome=self.nome, ano=self.ano, quadrimestre=self.quadrimestre,
            numerador=int(row["numerador"] or 0), denominador=int(row["denominador"] or 0),
            componente=self.componente, bloco=self.bloco, invertido=self.invertido,
            meta=self.meta, nota_tecnica=self.nota_tecnica,
        )


# =============================================================================
# C1 — Mais acesso à APS  (sim/não)
# =============================================================================
class IndicadorC1(_BaseQualidade):
    codigo = "C1"
    nome = "Mais acesso à APS"
    descricao_numerador = "Pessoas cadastradas com atendimento individual no quadrimestre"
    descricao_denominador = "Total de pessoas cadastradas vivas"
    meta = 70.0
    nota_tecnica = "NT SAPS/MS 2025 — Componente Qualidade"

    SQL = """
    WITH elegiveis AS (
        SELECT co_seq_fat_cidadao_pec AS id FROM tb_fat_cidadao_pec
        WHERE COALESCE(st_deletar, 0) = 0 AND COALESCE(st_faleceu, 0) = 0
    ),
    com_atend AS (
        SELECT DISTINCT fai.co_fat_cidadao_pec
        FROM tb_fat_atendimento_individual fai
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
    )
    SELECT COUNT(*) AS denominador,
           SUM(CASE WHEN id IN (SELECT co_fat_cidadao_pec FROM com_atend) THEN 1 ELSE 0 END) AS numerador
    FROM elegiveis
    """
    SQL_DETALHE = f"""
    WITH elegiveis AS (
        SELECT co_seq_fat_cidadao_pec AS co_fat_cidadao_pec FROM tb_fat_cidadao_pec
        WHERE COALESCE(st_deletar, 0) = 0 AND COALESCE(st_faleceu, 0) = 0
    ),
    ultima AS (
        SELECT fai.co_fat_cidadao_pec, MAX(t.dt_registro) AS dt_ultima
        FROM tb_fat_atendimento_individual fai
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
        GROUP BY fai.co_fat_cidadao_pec
    ),
    gp AS (SELECT * FROM elegiveis)
    SELECT
      {_pac_detalhe_cols()},
      u.dt_ultima,
      (u.dt_ultima BETWEEN %(ini)s ::date AND %(fim)s ::date) AS atingiu,
      ARRAY_REMOVE(ARRAY[
        CASE WHEN u.dt_ultima IS NULL THEN 'Nunca teve atendimento individual' END,
        CASE WHEN u.dt_ultima IS NOT NULL AND u.dt_ultima < %(ini)s ::date
             THEN 'Último atendimento em ' || to_char(u.dt_ultima, 'DD/MM/YYYY') END
      ], NULL) AS pendencias
    FROM gp
    {PAC_JOINS}
    LEFT JOIN ultima u ON u.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    ORDER BY atingiu DESC NULLS LAST, c.no_cidadao
    LIMIT 3000
    """

    def calcular(self) -> ResultadoIndicador:
        return self._calc(self.SQL)
    def detalhar(self) -> list[dict]:
        return query(self.SQL_DETALHE, self._params())


# =============================================================================
# C2 — Cuidado ao desenvolvimento infantil (0-2 anos, sim/não)
# =============================================================================
class IndicadorC2(_BaseQualidade):
    codigo = "C2"
    nome = "Cuidado ao desenvolvimento infantil (0-2a)"
    descricao_numerador = "Crianças 0-2 anos com atendimento de puericultura no quadrimestre"
    descricao_denominador = "Crianças 0-2 anos cadastradas"
    meta = 60.0

    SQL = """
    WITH criancas AS (
        SELECT c.co_seq_fat_cidadao_pec AS id
        FROM tb_fat_cidadao_pec c
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        WHERE COALESCE(c.st_faleceu, 0) = 0
          AND t.dt_registro > (%(fim)s ::date - INTERVAL '2 years')::date
    ),
    com_puer AS (
        SELECT DISTINCT rc.co_fat_cidadao_pec AS id
        FROM tb_fat_rel_op_crianca rc
        WHERE rc.dt_atend_puericultura BETWEEN %(ini)s ::date AND %(fim)s ::date
    )
    SELECT COUNT(*) AS denominador,
           SUM(CASE WHEN id IN (SELECT id FROM com_puer) THEN 1 ELSE 0 END) AS numerador
    FROM criancas
    """
    SQL_DETALHE = f"""
    WITH criancas AS (
        SELECT c.co_seq_fat_cidadao_pec AS co_fat_cidadao_pec
        FROM tb_fat_cidadao_pec c
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        WHERE COALESCE(c.st_faleceu, 0) = 0
          AND t.dt_registro > (%(fim)s ::date - INTERVAL '2 years')::date
    ),
    rc_agg AS (
        SELECT co_fat_cidadao_pec, MAX(dt_atend_puericultura) AS dt_puer
        FROM tb_fat_rel_op_crianca GROUP BY co_fat_cidadao_pec
    ),
    gp AS (SELECT * FROM criancas)
    SELECT
      {_pac_detalhe_cols()},
      r.dt_puer,
      (r.dt_puer BETWEEN %(ini)s ::date AND %(fim)s ::date) AS atingiu,
      ARRAY_REMOVE(ARRAY[
        CASE WHEN r.dt_puer IS NULL THEN 'Sem registro de puericultura' END,
        CASE WHEN r.dt_puer IS NOT NULL AND r.dt_puer < %(ini)s ::date
             THEN 'Última puericultura em ' || to_char(r.dt_puer, 'DD/MM/YYYY') END
      ], NULL) AS pendencias
    FROM gp
    {PAC_JOINS}
    LEFT JOIN rc_agg r ON r.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    ORDER BY atingiu DESC NULLS LAST, c.no_cidadao
    """

    def calcular(self) -> ResultadoIndicador:
        return self._calc(self.SQL)
    def detalhar(self) -> list[dict]:
        return query(self.SQL_DETALHE, self._params())


# =============================================================================
# C3 — Cuidado à gestante/puérpera (sim/não, deriva do ISF-01/02)
# =============================================================================
class IndicadorC3(_BaseQualidade):
    codigo = "C3"
    nome = "Cuidado à gestante e puérpera"
    descricao_numerador = "Gestantes com acompanhamento (pré-natal + odonto + VDRL + HIV)"
    descricao_denominador = "Gestantes identificadas no quadrimestre"
    meta = 60.0

    SQL = """
    WITH gp AS (
        SELECT g.co_fat_cidadao_pec,
               MIN(g.dt_inicio_gestacao) AS dt_inicio,
               MAX(COALESCE(g.dt_inicio_puerperio, %(fim)s ::date + INTERVAL '300 days'))::date AS dt_fim,
               BOOL_OR(COALESCE(g.st_solicitacao_vdrl,0)=1) AS vdrl_ok,
               MAX(g.dt_fao_ultimo) AS fao,
               MAX(g.dt_ultima_fai_pre_natal) AS fai
        FROM tb_fat_rel_op_gestante g
        WHERE g.dt_inicio_gestacao <= %(fim)s ::date
          AND (g.dt_inicio_puerperio IS NULL OR g.dt_inicio_puerperio > %(ini)s ::date)
        GROUP BY g.co_fat_cidadao_pec
    ),
    hiv AS (
        SELECT DISTINCT pr.co_fat_cidadao_pec FROM tb_fat_atd_ind_procedimentos pr
        LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
        LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
        WHERE (UPPER(COALESCE(pa.ds_proced,'')) LIKE '%%HIV%%' OR UPPER(COALESCE(ps.ds_proced,'')) LIKE '%%HIV%%')
    )
    SELECT COUNT(*) AS denominador,
           SUM(CASE WHEN gp.vdrl_ok
                     AND gp.fao BETWEEN gp.dt_inicio AND gp.dt_fim
                     AND gp.fai IS NOT NULL
                     AND gp.co_fat_cidadao_pec IN (SELECT co_fat_cidadao_pec FROM hiv)
                   THEN 1 ELSE 0 END) AS numerador
    FROM gp
    """
    SQL_DETALHE = f"""
    WITH gp AS (
        SELECT g.co_fat_cidadao_pec,
               MIN(g.dt_inicio_gestacao) AS dt_inicio,
               MAX(COALESCE(g.dt_inicio_puerperio, %(fim)s ::date + INTERVAL '300 days'))::date AS dt_fim,
               BOOL_OR(COALESCE(g.st_solicitacao_vdrl,0)=1) AS vdrl_ok,
               MAX(g.dt_fao_ultimo) AS fao,
               MAX(g.dt_ultima_fai_pre_natal) AS fai
        FROM tb_fat_rel_op_gestante g
        WHERE g.dt_inicio_gestacao <= %(fim)s ::date
          AND (g.dt_inicio_puerperio IS NULL OR g.dt_inicio_puerperio > %(ini)s ::date)
        GROUP BY g.co_fat_cidadao_pec
    ),
    hiv AS (
        SELECT DISTINCT pr.co_fat_cidadao_pec FROM tb_fat_atd_ind_procedimentos pr
        LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
        LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
        WHERE (UPPER(COALESCE(pa.ds_proced,'')) LIKE '%%HIV%%' OR UPPER(COALESCE(ps.ds_proced,'')) LIKE '%%HIV%%')
    )
    SELECT {_pac_detalhe_cols()},
      gp.dt_inicio AS dt_inicio_gestacao,
      gp.vdrl_ok, gp.fao AS dt_odonto, gp.fai AS dt_pre_natal,
      (gp.co_fat_cidadao_pec IN (SELECT co_fat_cidadao_pec FROM hiv)) AS hiv_ok,
      (gp.vdrl_ok
       AND gp.fao BETWEEN gp.dt_inicio AND gp.dt_fim
       AND gp.fai IS NOT NULL
       AND gp.co_fat_cidadao_pec IN (SELECT co_fat_cidadao_pec FROM hiv)) AS atingiu,
      ARRAY_REMOVE(ARRAY[
        CASE WHEN NOT gp.vdrl_ok THEN 'VDRL pendente' END,
        CASE WHEN gp.co_fat_cidadao_pec NOT IN (SELECT co_fat_cidadao_pec FROM hiv) THEN 'HIV pendente' END,
        CASE WHEN gp.fao IS NULL OR gp.fao < gp.dt_inicio THEN 'Atendimento odontológico pendente' END,
        CASE WHEN gp.fai IS NULL THEN 'Sem FAI de pré-natal' END
      ], NULL) AS pendencias
    FROM gp
    {PAC_JOINS}
    ORDER BY atingiu DESC, c.no_cidadao
    """

    def calcular(self) -> ResultadoIndicador:
        return self._calc(self.SQL)
    def detalhar(self) -> list[dict]:
        return query(self.SQL_DETALHE, self._params())


# =============================================================================
# C4 — Cuidado às pessoas com diabetes (PONTUAÇÃO 0-100)
# Pontuação por pessoa elegível:
#   35 pts — consulta médica/enfermagem + PA aferida últimos 6 meses (FAI 6m)
#   15 pts — registro de peso e altura últimos 12 meses (proxy: FAI 12m)
#   20 pts — 3+ visitas domiciliares ACS últimos 12 meses
#   15 pts — hemoglobina glicada solicitada últimos 12 meses
#   15 pts — avaliação de pé diabético (busca por procedimento relacionado)
# =============================================================================
class IndicadorC4(_BaseQualidade):
    codigo = "C4"
    nome = "Cuidado às pessoas com diabetes"
    descricao_numerador = "Σ pontos obtidos (0-100 por diabético)"
    descricao_denominador = "100 × nº diabéticos elegíveis"
    meta = 60.0
    nota_tecnica = "NT SAPS/MS 2025 — Componente Qualidade (pontuação)"

    SQL = f"""
    WITH dm AS (
        SELECT DISTINCT r.co_fat_cidadao_pec
        FROM tb_fat_rel_op_risco_cardio r
        JOIN tb_fat_cidadao_pec c ON c.co_seq_fat_cidadao_pec = r.co_fat_cidadao_pec
        WHERE (r.dt_diabetes_fci_sim IS NOT NULL OR r.dt_diabetes_fai IS NOT NULL)
          AND COALESCE(c.st_faleceu, 0) = 0 AND c.co_dim_equipe_vinc > 1
    ),
    {_CTE_ACOES},
    hba1c AS (
        SELECT co_fat_cidadao_pec, MAX(dt_exame) AS dt_exame FROM (
            SELECT e.co_fat_cidadao_pec, COALESCE(e.dt_realizacao, e.dt_solicitacao) AS dt_exame
            FROM tb_fat_atd_ind_exames e
            JOIN tb_dim_procedimento p ON p.co_seq_dim_procedimento = e.co_dim_procedimento
            WHERE UPPER(p.ds_proced) LIKE '%%GLICAD%%' OR UPPER(p.ds_proced) LIKE '%%HBA1C%%'
               OR UPPER(p.ds_proced) LIKE '%%GLICOSIL%%' OR UPPER(p.ds_proced) LIKE '%%HEMOGLOBINA GLIC%%'
            UNION ALL
            SELECT pr.co_fat_cidadao_pec, t.dt_registro
            FROM tb_fat_atd_ind_procedimentos pr
            JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = pr.co_dim_tempo
            LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
            LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
            WHERE UPPER(COALESCE(pa.ds_proced,'')) LIKE '%%GLICAD%%' OR UPPER(COALESCE(pa.ds_proced,'')) LIKE '%%HBA1C%%'
               OR UPPER(COALESCE(ps.ds_proced,'')) LIKE '%%GLICAD%%' OR UPPER(COALESCE(ps.ds_proced,'')) LIKE '%%HBA1C%%'
               OR UPPER(COALESCE(pa.ds_proced,'')) LIKE '%%HEMOGLOBINA GLIC%%'
               OR UPPER(COALESCE(ps.ds_proced,'')) LIKE '%%HEMOGLOBINA GLIC%%'
        ) u WHERE dt_exame IS NOT NULL GROUP BY co_fat_cidadao_pec
    ),
    pe_dm AS (
        SELECT pr.co_fat_cidadao_pec, MAX(t.dt_registro) AS dt_pe
        FROM tb_fat_atd_ind_procedimentos pr
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = pr.co_dim_tempo
        LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
        LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
        WHERE UPPER(COALESCE(pa.ds_proced,'')) LIKE '%%P%%DIABET%%'
           OR UPPER(COALESCE(ps.ds_proced,'')) LIKE '%%P%%DIABET%%'
           OR UPPER(COALESCE(pa.ds_proced,'')) LIKE '%%SENSIBILIDADE%%'
           OR UPPER(COALESCE(ps.ds_proced,'')) LIKE '%%SENSIBILIDADE%%'
        GROUP BY pr.co_fat_cidadao_pec
    ),
    scores AS (
        SELECT dm.co_fat_cidadao_pec,
          (CASE WHEN f.dt_fai_6m IS NOT NULL THEN 20 ELSE 0 END
         + CASE WHEN f.dt_pa_6m IS NOT NULL THEN 15 ELSE 0 END
         + CASE WHEN COALESCE(f.qt_pa_al_12m, 0) > 0 THEN 15 ELSE 0 END
         + CASE WHEN COALESCE(v.qt_vd_12m, 0) >= 3 THEN 20 ELSE 0 END
         + CASE WHEN h.dt_exame >= (%(fim)s::date - INTERVAL '12 months')::date THEN 15 ELSE 0 END
         + CASE WHEN pe.dt_pe >= (%(fim)s::date - INTERVAL '12 months')::date THEN 15 ELSE 0 END
          ) AS pontos
        FROM dm
        LEFT JOIN fai_acoes f ON f.co_fat_cidadao_pec = dm.co_fat_cidadao_pec
        LEFT JOIN vd_acoes  v ON v.co_fat_cidadao_pec = dm.co_fat_cidadao_pec
        LEFT JOIN hba1c     h ON h.co_fat_cidadao_pec = dm.co_fat_cidadao_pec
        LEFT JOIN pe_dm     pe ON pe.co_fat_cidadao_pec = dm.co_fat_cidadao_pec
    )
    SELECT (COUNT(*) * 100) AS denominador,
           COALESCE(SUM(pontos), 0) AS numerador
    FROM scores
    """
    SQL_DETALHE = f"""
    WITH dm AS (
        SELECT DISTINCT r.co_fat_cidadao_pec
        FROM tb_fat_rel_op_risco_cardio r
        JOIN tb_fat_cidadao_pec c ON c.co_seq_fat_cidadao_pec = r.co_fat_cidadao_pec
        WHERE (r.dt_diabetes_fci_sim IS NOT NULL OR r.dt_diabetes_fai IS NOT NULL)
          AND COALESCE(c.st_faleceu, 0) = 0 AND c.co_dim_equipe_vinc > 1
    ),
    {_CTE_ACOES},
    hba1c AS (
        SELECT co_fat_cidadao_pec, MAX(dt_exame) AS dt_exame FROM (
            SELECT e.co_fat_cidadao_pec, COALESCE(e.dt_realizacao, e.dt_solicitacao) AS dt_exame
            FROM tb_fat_atd_ind_exames e
            JOIN tb_dim_procedimento p ON p.co_seq_dim_procedimento = e.co_dim_procedimento
            WHERE UPPER(p.ds_proced) LIKE '%%GLICAD%%' OR UPPER(p.ds_proced) LIKE '%%HBA1C%%'
               OR UPPER(p.ds_proced) LIKE '%%GLICOSIL%%' OR UPPER(p.ds_proced) LIKE '%%HEMOGLOBINA GLIC%%'
            UNION ALL
            SELECT pr.co_fat_cidadao_pec, t.dt_registro
            FROM tb_fat_atd_ind_procedimentos pr
            JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = pr.co_dim_tempo
            LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
            LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
            WHERE UPPER(COALESCE(pa.ds_proced,'')) LIKE '%%GLICAD%%' OR UPPER(COALESCE(pa.ds_proced,'')) LIKE '%%HBA1C%%'
               OR UPPER(COALESCE(ps.ds_proced,'')) LIKE '%%GLICAD%%' OR UPPER(COALESCE(ps.ds_proced,'')) LIKE '%%HBA1C%%'
               OR UPPER(COALESCE(pa.ds_proced,'')) LIKE '%%HEMOGLOBINA GLIC%%'
               OR UPPER(COALESCE(ps.ds_proced,'')) LIKE '%%HEMOGLOBINA GLIC%%'
        ) u WHERE dt_exame IS NOT NULL GROUP BY co_fat_cidadao_pec
    ),
    pe_dm AS (
        SELECT pr.co_fat_cidadao_pec, MAX(t.dt_registro) AS dt_pe
        FROM tb_fat_atd_ind_procedimentos pr
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = pr.co_dim_tempo
        LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
        LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
        WHERE UPPER(COALESCE(pa.ds_proced,'')) LIKE '%%P%%DIABET%%'
           OR UPPER(COALESCE(ps.ds_proced,'')) LIKE '%%P%%DIABET%%'
           OR UPPER(COALESCE(pa.ds_proced,'')) LIKE '%%SENSIBILIDADE%%'
           OR UPPER(COALESCE(ps.ds_proced,'')) LIKE '%%SENSIBILIDADE%%'
        GROUP BY pr.co_fat_cidadao_pec
    ),
    gp AS (SELECT * FROM dm)
    SELECT {_pac_detalhe_cols()},
      f.dt_fai_6m, f.dt_pa_6m, f.qt_pa_al_12m, COALESCE(v.qt_vd_12m, 0) AS qt_vd_12m,
      h.dt_exame AS dt_hba1c, pe.dt_pe,
      (CASE WHEN f.dt_fai_6m IS NOT NULL THEN 20 ELSE 0 END
     + CASE WHEN f.dt_pa_6m IS NOT NULL THEN 15 ELSE 0 END
     + CASE WHEN COALESCE(f.qt_pa_al_12m, 0) > 0 THEN 15 ELSE 0 END
     + CASE WHEN COALESCE(v.qt_vd_12m, 0) >= 3 THEN 20 ELSE 0 END
     + CASE WHEN h.dt_exame >= (%(fim)s::date - INTERVAL '12 months')::date THEN 15 ELSE 0 END
     + CASE WHEN pe.dt_pe >= (%(fim)s::date - INTERVAL '12 months')::date THEN 15 ELSE 0 END
      ) AS pontos,
      (CASE WHEN f.dt_fai_6m IS NOT NULL THEN 20 ELSE 0 END
     + CASE WHEN f.dt_pa_6m IS NOT NULL THEN 15 ELSE 0 END
     + CASE WHEN COALESCE(f.qt_pa_al_12m, 0) > 0 THEN 15 ELSE 0 END
     + CASE WHEN COALESCE(v.qt_vd_12m, 0) >= 3 THEN 20 ELSE 0 END
     + CASE WHEN h.dt_exame >= (%(fim)s::date - INTERVAL '12 months')::date THEN 15 ELSE 0 END
     + CASE WHEN pe.dt_pe >= (%(fim)s::date - INTERVAL '12 months')::date THEN 15 ELSE 0 END
      ) >= 70 AS atingiu,
      ARRAY_REMOVE(ARRAY[
        CASE WHEN f.dt_fai_6m IS NULL THEN '-20 pts: sem consulta nos últimos 6 meses' END,
        CASE WHEN f.dt_pa_6m IS NULL THEN '-15 pts: PA não aferida em 6m' END,
        CASE WHEN COALESCE(f.qt_pa_al_12m, 0) = 0 THEN '-15 pts: sem peso/altura em 12m' END,
        CASE WHEN COALESCE(v.qt_vd_12m, 0) < 3 THEN '-20 pts: menos de 3 visitas ACS em 12m' END,
        CASE WHEN h.dt_exame IS NULL OR h.dt_exame < (%(fim)s::date - INTERVAL '12 months')::date
             THEN '-15 pts: HbA1c não solicitada em 12m' END,
        CASE WHEN pe.dt_pe IS NULL OR pe.dt_pe < (%(fim)s::date - INTERVAL '12 months')::date
             THEN '-15 pts: avaliação de pé diabético ausente em 12m' END
      ], NULL) AS pendencias
    FROM gp
    {PAC_JOINS}
    LEFT JOIN fai_acoes f ON f.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    LEFT JOIN vd_acoes  v ON v.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    LEFT JOIN hba1c     h ON h.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    LEFT JOIN pe_dm     pe ON pe.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    ORDER BY pontos DESC NULLS LAST, c.no_cidadao
    """

    def calcular(self) -> ResultadoIndicador:
        return self._calc(self.SQL)
    def detalhar(self) -> list[dict]:
        return query(self.SQL_DETALHE, self._params())


# =============================================================================
# C5 — Cuidado às pessoas com hipertensão (PONTUAÇÃO 0-100)
# Pontuação por pessoa elegível (hipertensa):
#   25 pts — consulta médica/enfermagem últimos 6 meses (FAI 6m)
#   25 pts — PA aferida últimos 6 meses (proxy: FAI 6m — PA é tomada em toda consulta)
#   25 pts — 3+ visitas domiciliares ACS últimos 12 meses
#   25 pts — registro de peso e altura últimos 12 meses (proxy: FAI 12m)
# =============================================================================
class IndicadorC5(_BaseQualidade):
    codigo = "C5"
    nome = "Cuidado às pessoas com hipertensão"
    descricao_numerador = "Σ pontos obtidos (0-100 por hipertenso)"
    descricao_denominador = "100 × nº hipertensos elegíveis"
    meta = 60.0
    nota_tecnica = "NT SAPS/MS 2025 — Componente Qualidade (pontuação)"

    SQL = f"""
    WITH hip AS (
        SELECT DISTINCT r.co_fat_cidadao_pec
        FROM tb_fat_rel_op_risco_cardio r
        JOIN tb_fat_cidadao_pec c ON c.co_seq_fat_cidadao_pec = r.co_fat_cidadao_pec
        WHERE (r.dt_hiprtnsao_arterial_fci_sim IS NOT NULL OR r.dt_hipertensao_arterial_fai IS NOT NULL)
          AND COALESCE(c.st_faleceu, 0) = 0 AND c.co_dim_equipe_vinc > 1
    ),
    {_CTE_ACOES},
    scores AS (
        SELECT hip.co_fat_cidadao_pec,
          (CASE WHEN f.dt_fai_6m IS NOT NULL THEN 25 ELSE 0 END
         + CASE WHEN f.dt_pa_6m IS NOT NULL THEN 25 ELSE 0 END
         + CASE WHEN COALESCE(v.qt_vd_12m, 0) >= 3 THEN 25 ELSE 0 END
         + CASE WHEN COALESCE(f.qt_pa_al_12m, 0) > 0 THEN 25 ELSE 0 END
          ) AS pontos
        FROM hip
        LEFT JOIN fai_acoes f ON f.co_fat_cidadao_pec = hip.co_fat_cidadao_pec
        LEFT JOIN vd_acoes  v ON v.co_fat_cidadao_pec = hip.co_fat_cidadao_pec
    )
    SELECT (COUNT(*) * 100) AS denominador,
           COALESCE(SUM(pontos), 0) AS numerador
    FROM scores
    """
    SQL_DETALHE = f"""
    WITH hip AS (
        SELECT DISTINCT r.co_fat_cidadao_pec
        FROM tb_fat_rel_op_risco_cardio r
        JOIN tb_fat_cidadao_pec c ON c.co_seq_fat_cidadao_pec = r.co_fat_cidadao_pec
        WHERE (r.dt_hiprtnsao_arterial_fci_sim IS NOT NULL OR r.dt_hipertensao_arterial_fai IS NOT NULL)
          AND COALESCE(c.st_faleceu, 0) = 0 AND c.co_dim_equipe_vinc > 1
    ),
    {_CTE_ACOES},
    gp AS (SELECT * FROM hip)
    SELECT {_pac_detalhe_cols()},
      f.dt_fai_6m, f.dt_pa_6m, f.qt_pa_al_12m, COALESCE(v.qt_vd_12m, 0) AS qt_vd_12m,
      (CASE WHEN f.dt_fai_6m IS NOT NULL THEN 25 ELSE 0 END
     + CASE WHEN f.dt_pa_6m IS NOT NULL THEN 25 ELSE 0 END
     + CASE WHEN COALESCE(v.qt_vd_12m, 0) >= 3 THEN 25 ELSE 0 END
     + CASE WHEN COALESCE(f.qt_pa_al_12m, 0) > 0 THEN 25 ELSE 0 END
      ) AS pontos,
      (CASE WHEN f.dt_fai_6m IS NOT NULL THEN 25 ELSE 0 END
     + CASE WHEN f.dt_pa_6m IS NOT NULL THEN 25 ELSE 0 END
     + CASE WHEN COALESCE(v.qt_vd_12m, 0) >= 3 THEN 25 ELSE 0 END
     + CASE WHEN COALESCE(f.qt_pa_al_12m, 0) > 0 THEN 25 ELSE 0 END
      ) >= 70 AS atingiu,
      ARRAY_REMOVE(ARRAY[
        CASE WHEN f.dt_fai_6m IS NULL THEN '-25 pts: sem consulta nos últimos 6 meses' END,
        CASE WHEN f.dt_pa_6m IS NULL THEN '-25 pts: PA não aferida em 6m' END,
        CASE WHEN COALESCE(v.qt_vd_12m, 0) < 3 THEN '-25 pts: menos de 3 visitas ACS em 12m' END,
        CASE WHEN COALESCE(f.qt_pa_al_12m, 0) = 0 THEN '-25 pts: sem peso/altura 12m' END
      ], NULL) AS pendencias
    FROM gp
    {PAC_JOINS}
    LEFT JOIN fai_acoes f ON f.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    LEFT JOIN vd_acoes  v ON v.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    ORDER BY pontos DESC NULLS LAST, c.no_cidadao
    """

    def calcular(self) -> ResultadoIndicador:
        return self._calc(self.SQL)
    def detalhar(self) -> list[dict]:
        return query(self.SQL_DETALHE, self._params())


# =============================================================================
# C6 — Cuidado integral à pessoa idosa (PONTUAÇÃO 0-100)
# Pontuação por pessoa elegível (60+):
#   25 pts — consulta médica/enfermagem últimos 12 meses (FAI 12m)
#   25 pts — 2+ registros de peso e altura últimos 12 meses (proxy: 2+ FAI 12m)
#   25 pts — 2+ visitas domiciliares ACS últimos 12 meses
#   25 pts — vacina influenza na última campanha (12 meses)
# =============================================================================
class IndicadorC6(_BaseQualidade):
    codigo = "C6"
    nome = "Cuidado integral à pessoa idosa"
    descricao_numerador = "Σ pontos obtidos (0-100 por idoso)"
    descricao_denominador = "100 × nº idosos elegíveis"
    meta = 60.0
    nota_tecnica = "NT SAPS/MS 2025 — Componente Qualidade (pontuação)"

    SQL = f"""
    WITH idosos AS (
        SELECT c.co_seq_fat_cidadao_pec AS co_fat_cidadao_pec
        FROM tb_fat_cidadao_pec c
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        WHERE COALESCE(c.st_faleceu, 0) = 0 AND COALESCE(c.st_deletar, 0) = 0
          AND c.co_dim_equipe_vinc > 1
          AND (t.dt_registro + INTERVAL '60 years')::date <= %(fim)s::date
    ),
    {_CTE_ACOES},
    influenza AS (
        SELECT DISTINCT v.co_fat_cidadao_pec, MAX(t.dt_registro) AS dt_vac
        FROM tb_fat_vacinacao v
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = v.co_dim_tempo
        WHERE v.ds_filtro_imunobiologico LIKE '%%|39|%%'
           OR v.ds_filtro_imunobiologico LIKE '%%|24|%%'
           OR v.ds_filtro_imunobiologico LIKE '%%|88|%%'
        GROUP BY v.co_fat_cidadao_pec
    ),
    scores AS (
        SELECT i.co_fat_cidadao_pec,
          (CASE WHEN f.qt_fai_12m >= 1 THEN 25 ELSE 0 END
         + CASE WHEN COALESCE(f.qt_pa_al_12m, 0) >= 2 THEN 25 ELSE 0 END
         + CASE WHEN COALESCE(v.qt_vd_12m, 0) >= 2 THEN 25 ELSE 0 END
         + CASE WHEN inf.dt_vac >= (%(fim)s::date - INTERVAL '12 months')::date THEN 25 ELSE 0 END
          ) AS pontos
        FROM idosos i
        LEFT JOIN fai_acoes f ON f.co_fat_cidadao_pec = i.co_fat_cidadao_pec
        LEFT JOIN vd_acoes  v ON v.co_fat_cidadao_pec = i.co_fat_cidadao_pec
        LEFT JOIN influenza inf ON inf.co_fat_cidadao_pec = i.co_fat_cidadao_pec
    )
    SELECT (COUNT(*) * 100) AS denominador,
           COALESCE(SUM(pontos), 0) AS numerador
    FROM scores
    """
    SQL_DETALHE = f"""
    WITH idosos AS (
        SELECT c.co_seq_fat_cidadao_pec AS co_fat_cidadao_pec
        FROM tb_fat_cidadao_pec c
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        WHERE COALESCE(c.st_faleceu, 0) = 0 AND COALESCE(c.st_deletar, 0) = 0
          AND c.co_dim_equipe_vinc > 1
          AND (t.dt_registro + INTERVAL '60 years')::date <= %(fim)s::date
    ),
    {_CTE_ACOES},
    influenza AS (
        SELECT v.co_fat_cidadao_pec, MAX(t.dt_registro) AS dt_vac
        FROM tb_fat_vacinacao v
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = v.co_dim_tempo
        WHERE v.ds_filtro_imunobiologico LIKE '%%|39|%%'
           OR v.ds_filtro_imunobiologico LIKE '%%|24|%%'
           OR v.ds_filtro_imunobiologico LIKE '%%|88|%%'
        GROUP BY v.co_fat_cidadao_pec
    ),
    gp AS (SELECT * FROM idosos)
    SELECT {_pac_detalhe_cols()},
      f.qt_fai_12m, f.qt_pa_al_12m, COALESCE(v.qt_vd_12m, 0) AS qt_vd_12m, inf.dt_vac AS dt_influenza,
      (CASE WHEN f.qt_fai_12m >= 1 THEN 25 ELSE 0 END
     + CASE WHEN COALESCE(f.qt_pa_al_12m, 0) >= 2 THEN 25 ELSE 0 END
     + CASE WHEN COALESCE(v.qt_vd_12m, 0) >= 2 THEN 25 ELSE 0 END
     + CASE WHEN inf.dt_vac >= (%(fim)s::date - INTERVAL '12 months')::date THEN 25 ELSE 0 END
      ) AS pontos,
      (CASE WHEN f.qt_fai_12m >= 1 THEN 25 ELSE 0 END
     + CASE WHEN COALESCE(f.qt_pa_al_12m, 0) >= 2 THEN 25 ELSE 0 END
     + CASE WHEN COALESCE(v.qt_vd_12m, 0) >= 2 THEN 25 ELSE 0 END
     + CASE WHEN inf.dt_vac >= (%(fim)s::date - INTERVAL '12 months')::date THEN 25 ELSE 0 END
      ) >= 70 AS atingiu,
      ARRAY_REMOVE(ARRAY[
        CASE WHEN f.qt_fai_12m IS NULL OR f.qt_fai_12m = 0 THEN '-25 pts: sem consulta em 12m' END,
        CASE WHEN COALESCE(f.qt_pa_al_12m, 0) < 2 THEN '-25 pts: menos de 2 registros peso/altura em 12m' END,
        CASE WHEN COALESCE(v.qt_vd_12m, 0) < 2 THEN '-25 pts: menos de 2 visitas ACS em 12m' END,
        CASE WHEN inf.dt_vac IS NULL OR inf.dt_vac < (%(fim)s::date - INTERVAL '12 months')::date
             THEN '-25 pts: sem vacina influenza na última campanha' END
      ], NULL) AS pendencias
    FROM gp
    {PAC_JOINS}
    LEFT JOIN fai_acoes f ON f.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    LEFT JOIN vd_acoes  v ON v.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    LEFT JOIN influenza inf ON inf.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    ORDER BY pontos DESC NULLS LAST, c.no_cidadao
    LIMIT 3000
    """

    def calcular(self) -> ResultadoIndicador:
        return self._calc(self.SQL)
    def detalhar(self) -> list[dict]:
        return query(self.SQL_DETALHE, self._params())


# =============================================================================
# C7 — Atenção à saúde da mulher (PONTUAÇÃO 0-100)
# Elegíveis: mulheres 14-69 anos.
# Pontuação (faixas etárias recebem pontos apenas se elegíveis):
#   25 pts — 25-64a com citopatológico nos últimos 36 meses
#   25 pts — 14-69a com consulta de saúde da mulher nos últimos 12 meses (FAI 12m)
#   25 pts — 50-69a com mamografia nos últimos 24 meses
#   25 pts — 9-14a com vacina HPV (2 doses)
# Pessoas fora das faixas etárias específicas recebem 0 nessas linhas (normal).
# =============================================================================
class IndicadorC7(_BaseQualidade):
    codigo = "C7"
    nome = "Atenção à saúde da mulher (prevenção de câncer)"
    descricao_numerador = "Σ pontos obtidos (0-100 por mulher elegível)"
    descricao_denominador = "100 × nº mulheres elegíveis"
    meta = 45.0
    nota_tecnica = "NT SAPS/MS 2025 — Componente Qualidade (pontuação)"

    SQL = f"""
    WITH mulheres AS (
        SELECT c.co_seq_fat_cidadao_pec AS co_fat_cidadao_pec,
               tn.dt_registro AS dt_nasc,
               EXTRACT(YEAR FROM AGE(%(fim)s::date, tn.dt_registro))::int AS idade
        FROM tb_fat_cidadao_pec c
        JOIN tb_dim_tempo tn ON tn.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        WHERE c.co_dim_sexo = 2 AND COALESCE(c.st_faleceu, 0) = 0
          AND COALESCE(c.st_deletar, 0) = 0 AND c.co_dim_equipe_vinc > 1
          AND EXTRACT(YEAR FROM AGE(%(fim)s::date, tn.dt_registro)) BETWEEN 9 AND 69
    ),
    {_CTE_ACOES},
    coletas AS (
        SELECT pr.co_fat_cidadao_pec, MAX(t.dt_registro) AS ultima_cito
        FROM tb_fat_atd_ind_procedimentos pr
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = pr.co_dim_tempo
        LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
        LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
        WHERE UPPER(COALESCE(pa.ds_proced,'')) LIKE '%%CITOPATOL%%'
           OR UPPER(COALESCE(ps.ds_proced,'')) LIKE '%%CITOPATOL%%'
        GROUP BY pr.co_fat_cidadao_pec
    ),
    mamo AS (
        SELECT pr.co_fat_cidadao_pec, MAX(t.dt_registro) AS ultima_mamo
        FROM tb_fat_atd_ind_procedimentos pr
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = pr.co_dim_tempo
        LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
        LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
        WHERE UPPER(COALESCE(pa.ds_proced,'')) LIKE '%%MAMOGR%%'
           OR UPPER(COALESCE(ps.ds_proced,'')) LIKE '%%MAMOGR%%'
        GROUP BY pr.co_fat_cidadao_pec
    ),
    hpv AS (
        SELECT v.co_fat_cidadao_pec, COUNT(*) AS qt_doses
        FROM tb_fat_vacinacao v
        WHERE v.ds_filtro_imunobiologico LIKE '%%|44|%%'
        GROUP BY v.co_fat_cidadao_pec
    ),
    scores AS (
        SELECT m.co_fat_cidadao_pec,
          -- Pontos MÁXIMOS possíveis conforme faixa etária da mulher
          (CASE WHEN m.idade BETWEEN 25 AND 64 THEN 25 ELSE 0 END
         + CASE WHEN m.idade BETWEEN 14 AND 69 THEN 25 ELSE 0 END
         + CASE WHEN m.idade BETWEEN 50 AND 69 THEN 25 ELSE 0 END
         + CASE WHEN m.idade BETWEEN 9 AND 14 THEN 25 ELSE 0 END
          ) AS max_pontos,
          -- Pontos OBTIDOS
          (CASE WHEN m.idade BETWEEN 25 AND 64
                 AND c.ultima_cito >= (%(fim)s::date - INTERVAL '36 months')::date THEN 25 ELSE 0 END
         + CASE WHEN m.idade BETWEEN 14 AND 69 AND f.qt_fai_12m > 0 THEN 25 ELSE 0 END
         + CASE WHEN m.idade BETWEEN 50 AND 69
                 AND mm.ultima_mamo >= (%(fim)s::date - INTERVAL '24 months')::date THEN 25 ELSE 0 END
         + CASE WHEN m.idade BETWEEN 9 AND 14 AND hpv.qt_doses >= 2 THEN 25 ELSE 0 END
          ) AS pontos
        FROM mulheres m
        LEFT JOIN fai_acoes f ON f.co_fat_cidadao_pec = m.co_fat_cidadao_pec
        LEFT JOIN coletas  c ON c.co_fat_cidadao_pec = m.co_fat_cidadao_pec
        LEFT JOIN mamo    mm ON mm.co_fat_cidadao_pec = m.co_fat_cidadao_pec
        LEFT JOIN hpv     hpv ON hpv.co_fat_cidadao_pec = m.co_fat_cidadao_pec
    )
    SELECT COALESCE(SUM(max_pontos), 0) AS denominador,
           COALESCE(SUM(pontos), 0) AS numerador
    FROM scores
    """
    SQL_DETALHE = f"""
    WITH mulheres AS (
        SELECT c.co_seq_fat_cidadao_pec AS co_fat_cidadao_pec,
               tn.dt_registro AS dt_nasc,
               EXTRACT(YEAR FROM AGE(%(fim)s::date, tn.dt_registro))::int AS idade
        FROM tb_fat_cidadao_pec c
        JOIN tb_dim_tempo tn ON tn.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        WHERE c.co_dim_sexo = 2 AND COALESCE(c.st_faleceu, 0) = 0
          AND COALESCE(c.st_deletar, 0) = 0 AND c.co_dim_equipe_vinc > 1
          AND EXTRACT(YEAR FROM AGE(%(fim)s::date, tn.dt_registro)) BETWEEN 9 AND 69
    ),
    {_CTE_ACOES},
    coletas AS (
        SELECT pr.co_fat_cidadao_pec, MAX(t.dt_registro) AS ultima_cito
        FROM tb_fat_atd_ind_procedimentos pr
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = pr.co_dim_tempo
        LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
        LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
        WHERE UPPER(COALESCE(pa.ds_proced,'')) LIKE '%%CITOPATOL%%'
           OR UPPER(COALESCE(ps.ds_proced,'')) LIKE '%%CITOPATOL%%'
        GROUP BY pr.co_fat_cidadao_pec
    ),
    mamo AS (
        SELECT pr.co_fat_cidadao_pec, MAX(t.dt_registro) AS ultima_mamo
        FROM tb_fat_atd_ind_procedimentos pr
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = pr.co_dim_tempo
        LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
        LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
        WHERE UPPER(COALESCE(pa.ds_proced,'')) LIKE '%%MAMOGR%%'
           OR UPPER(COALESCE(ps.ds_proced,'')) LIKE '%%MAMOGR%%'
        GROUP BY pr.co_fat_cidadao_pec
    ),
    hpv AS (
        SELECT v.co_fat_cidadao_pec, COUNT(*) AS qt_doses
        FROM tb_fat_vacinacao v
        WHERE v.ds_filtro_imunobiologico LIKE '%%|44|%%'
        GROUP BY v.co_fat_cidadao_pec
    ),
    gp AS (SELECT * FROM mulheres)
    SELECT {_pac_detalhe_cols()},
      gp.idade, f.qt_fai_12m, c.ultima_cito, mm.ultima_mamo, COALESCE(hpv.qt_doses, 0) AS doses_hpv,
      (CASE WHEN gp.idade BETWEEN 25 AND 64 THEN 25 ELSE 0 END
     + CASE WHEN gp.idade BETWEEN 14 AND 69 THEN 25 ELSE 0 END
     + CASE WHEN gp.idade BETWEEN 50 AND 69 THEN 25 ELSE 0 END
     + CASE WHEN gp.idade BETWEEN 9 AND 14 THEN 25 ELSE 0 END
      ) AS max_pontos,
      (CASE WHEN gp.idade BETWEEN 25 AND 64
             AND c.ultima_cito >= (%(fim)s::date - INTERVAL '36 months')::date THEN 25 ELSE 0 END
     + CASE WHEN gp.idade BETWEEN 14 AND 69 AND f.qt_fai_12m > 0 THEN 25 ELSE 0 END
     + CASE WHEN gp.idade BETWEEN 50 AND 69
             AND mm.ultima_mamo >= (%(fim)s::date - INTERVAL '24 months')::date THEN 25 ELSE 0 END
     + CASE WHEN gp.idade BETWEEN 9 AND 14 AND hpv.qt_doses >= 2 THEN 25 ELSE 0 END
      ) AS pontos,
      ((CASE WHEN gp.idade BETWEEN 25 AND 64
              AND c.ultima_cito >= (%(fim)s::date - INTERVAL '36 months')::date THEN 25 ELSE 0 END
      + CASE WHEN gp.idade BETWEEN 14 AND 69 AND f.qt_fai_12m > 0 THEN 25 ELSE 0 END
      + CASE WHEN gp.idade BETWEEN 50 AND 69
              AND mm.ultima_mamo >= (%(fim)s::date - INTERVAL '24 months')::date THEN 25 ELSE 0 END
      + CASE WHEN gp.idade BETWEEN 9 AND 14 AND hpv.qt_doses >= 2 THEN 25 ELSE 0 END)
       * 2 >=
       (CASE WHEN gp.idade BETWEEN 25 AND 64 THEN 25 ELSE 0 END
      + CASE WHEN gp.idade BETWEEN 14 AND 69 THEN 25 ELSE 0 END
      + CASE WHEN gp.idade BETWEEN 50 AND 69 THEN 25 ELSE 0 END
      + CASE WHEN gp.idade BETWEEN 9 AND 14 THEN 25 ELSE 0 END)
      ) AS atingiu,
      ARRAY_REMOVE(ARRAY[
        CASE WHEN gp.idade BETWEEN 25 AND 64
              AND (c.ultima_cito IS NULL OR c.ultima_cito < (%(fim)s::date - INTERVAL '36 months')::date)
             THEN '-25 pts: citopatológico há mais de 36 meses (25-64a)' END,
        CASE WHEN f.qt_fai_12m IS NULL OR f.qt_fai_12m = 0
             THEN '-25 pts: sem consulta de saúde da mulher em 12m' END,
        CASE WHEN gp.idade BETWEEN 50 AND 69
              AND (mm.ultima_mamo IS NULL OR mm.ultima_mamo < (%(fim)s::date - INTERVAL '24 months')::date)
             THEN '-25 pts: mamografia há mais de 24 meses (50-69a)' END,
        CASE WHEN gp.idade BETWEEN 9 AND 14 AND COALESCE(hpv.qt_doses, 0) < 2
             THEN '-25 pts: menos de 2 doses HPV (9-14a)' END
      ], NULL) AS pendencias
    FROM gp
    {PAC_JOINS}
    LEFT JOIN fai_acoes f ON f.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    LEFT JOIN coletas  c ON c.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    LEFT JOIN mamo    mm ON mm.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    LEFT JOIN hpv     hpv ON hpv.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    ORDER BY pontos DESC NULLS LAST, c.no_cidadao
    LIMIT 3000
    """

    def calcular(self) -> ResultadoIndicador:
        return self._calc(self.SQL)
    def detalhar(self) -> list[dict]:
        return query(self.SQL_DETALHE, self._params())
