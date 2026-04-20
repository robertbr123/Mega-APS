"""Bloco B — Saúde Bucal eSB (B1-B6).

Referência: Nota Técnica SAPS/MS 2025 — novos indicadores do Componente
Qualidade / saúde bucal. Total de 6 indicadores.
"""
from __future__ import annotations
from app.db.connection import query
from app.indicadores.base import IndicadorBase, ResultadoIndicador


PAC_JOINS = """
LEFT JOIN tb_fat_cidadao_pec  c  ON c.co_seq_fat_cidadao_pec = gp.co_fat_cidadao_pec
LEFT JOIN tb_dim_tempo        tn ON tn.co_seq_dim_tempo      = c.co_dim_tempo_nascimento
LEFT JOIN tb_dim_equipe       eq ON eq.co_seq_dim_equipe     = c.co_dim_equipe_vinc
LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
"""

PAC_COLS = """
    gp.co_fat_cidadao_pec AS id,
    c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
    c.nu_telefone_celular AS telefone,
    tn.dt_registro AS dt_nascimento,
    eq.no_equipe, eq.nu_ine,
    us.no_unidade_saude, us.nu_cnes
"""


class _BaseSB(IndicadorBase):
    componente = "SAUDE_BUCAL"
    bloco = "B"
    nota_tecnica = "NT SAPS/MS 2025 — Componente Qualidade (Saúde Bucal)"

    def _params(self):
        ini, fim = self.periodo
        return {"ini": ini, "fim": fim}

    def _calc(self, sql: str, params: dict | None = None) -> ResultadoIndicador:
        p = self._params()
        if params: p.update(params)
        rows = query(sql, p)
        row = rows[0] if rows else {"denominador": 0, "numerador": 0}
        return ResultadoIndicador(
            codigo=self.codigo, nome=self.nome, ano=self.ano, quadrimestre=self.quadrimestre,
            numerador=int(row["numerador"] or 0), denominador=int(row["denominador"] or 0),
            componente=self.componente, bloco=self.bloco, invertido=self.invertido,
            meta=self.meta, nota_tecnica=self.nota_tecnica,
        )


# =============================================================================
# B1 — Primeira consulta odontológica programática
# Denominador: população cadastrada
# Numerador: pessoas que tiveram primeira consulta odontológica programática no período
# =============================================================================
class IndicadorB1(_BaseSB):
    codigo = "B1"
    nome = "1ª consulta odontológica programática"
    descricao_numerador = "Pessoas com 1ª consulta odontológica programática no quadrimestre"
    descricao_denominador = "População cadastrada"
    meta = 10.0

    SQL_RESUMO = """
    WITH elegiveis AS (
        SELECT co_seq_fat_cidadao_pec AS id FROM tb_fat_cidadao_pec
        WHERE COALESCE(st_deletar, 0) = 0 AND COALESCE(st_faleceu, 0) = 0
    ),
    pc AS (
        SELECT DISTINCT fao.co_fat_cidadao_pec
        FROM tb_fat_atendimento_odonto fao
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fao.co_dim_tempo
        JOIN tb_dim_tipo_consulta_odonto tc ON tc.co_seq_dim_tipo_cnsulta_odonto = fao.co_dim_tipo_consulta
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
          AND (UPPER(tc.ds_tipo_consulta_odonto) LIKE %(k1)s
               OR UPPER(tc.ds_tipo_consulta_odonto) LIKE %(k2)s)
    )
    SELECT COUNT(*) AS denominador,
           SUM(CASE WHEN id IN (SELECT co_fat_cidadao_pec FROM pc) THEN 1 ELSE 0 END) AS numerador
    FROM elegiveis
    """
    SQL_DETALHE = f"""
    WITH pc AS (
        SELECT fao.co_fat_cidadao_pec, MIN(t.dt_registro) AS dt_primeira
        FROM tb_fat_atendimento_odonto fao
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fao.co_dim_tempo
        JOIN tb_dim_tipo_consulta_odonto tc ON tc.co_seq_dim_tipo_cnsulta_odonto = fao.co_dim_tipo_consulta
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
          AND (UPPER(tc.ds_tipo_consulta_odonto) LIKE %(k1)s OR UPPER(tc.ds_tipo_consulta_odonto) LIKE %(k2)s)
        GROUP BY fao.co_fat_cidadao_pec
    ),
    gp AS (
        SELECT p.co_fat_cidadao_pec, p.dt_primeira FROM pc p
    )
    SELECT {PAC_COLS},
      gp.dt_primeira,
      true AS atingiu,
      ARRAY[]::text[] AS pendencias
    FROM gp
    {PAC_JOINS}
    ORDER BY gp.dt_primeira DESC
    LIMIT 2000
    """

    def _params(self):
        p = super()._params()
        p.update({"k1": "%PROGRAMAT%", "k2": "%PRIMEIRA%"})
        return p

    def calcular(self) -> ResultadoIndicador:
        return self._calc(self.SQL_RESUMO)
    def detalhar(self) -> list[dict]:
        return query(self.SQL_DETALHE, self._params())


# =============================================================================
# B2 — Tratamento odontológico concluído
# Numerador: tratamentos odontológicos concluídos no período
# Denominador: primeiras consultas odontológicas no período
# =============================================================================
class IndicadorB2(_BaseSB):
    codigo = "B2"
    nome = "Tratamento odontológico concluído"
    descricao_numerador = "Cidadãos com tratamento concluído no período"
    descricao_denominador = "Cidadãos com 1ª consulta odontológica no período"
    meta = 40.0

    SQL_RESUMO = """
    WITH pc AS (
        SELECT DISTINCT fao.co_fat_cidadao_pec
        FROM tb_fat_atendimento_odonto fao
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fao.co_dim_tempo
        JOIN tb_dim_tipo_consulta_odonto tc ON tc.co_seq_dim_tipo_cnsulta_odonto = fao.co_dim_tipo_consulta
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
          AND (UPPER(tc.ds_tipo_consulta_odonto) LIKE '%%PROGRAMAT%%' OR UPPER(tc.ds_tipo_consulta_odonto) LIKE '%%PRIMEIRA%%')
    ),
    concluidos AS (
        SELECT DISTINCT fao.co_fat_cidadao_pec
        FROM tb_fat_atendimento_odonto fao
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fao.co_dim_tempo
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
          AND fao.st_conduta_alta_episodio = 1
    )
    SELECT COUNT(*) AS denominador,
           SUM(CASE WHEN pc.co_fat_cidadao_pec IN (SELECT co_fat_cidadao_pec FROM concluidos)
                   THEN 1 ELSE 0 END) AS numerador
    FROM pc
    """
    SQL_DETALHE = f"""
    WITH pc AS (
        SELECT fao.co_fat_cidadao_pec, MIN(t.dt_registro) AS dt_primeira
        FROM tb_fat_atendimento_odonto fao
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fao.co_dim_tempo
        JOIN tb_dim_tipo_consulta_odonto tc ON tc.co_seq_dim_tipo_cnsulta_odonto = fao.co_dim_tipo_consulta
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
          AND (UPPER(tc.ds_tipo_consulta_odonto) LIKE '%%PROGRAMAT%%' OR UPPER(tc.ds_tipo_consulta_odonto) LIKE '%%PRIMEIRA%%')
        GROUP BY fao.co_fat_cidadao_pec
    ),
    conc AS (
        SELECT fao.co_fat_cidadao_pec, MAX(t.dt_registro) AS dt_alta
        FROM tb_fat_atendimento_odonto fao
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fao.co_dim_tempo
        WHERE fao.st_conduta_alta_episodio = 1
        GROUP BY fao.co_fat_cidadao_pec
    ),
    gp AS (SELECT p.co_fat_cidadao_pec, p.dt_primeira FROM pc p)
    SELECT {PAC_COLS},
      gp.dt_primeira, cn.dt_alta,
      (cn.dt_alta IS NOT NULL AND cn.dt_alta >= gp.dt_primeira) AS atingiu,
      ARRAY_REMOVE(ARRAY[
        CASE WHEN cn.dt_alta IS NULL THEN 'Tratamento não concluído (sem alta)' END
      ], NULL) AS pendencias
    FROM gp
    {PAC_JOINS}
    LEFT JOIN conc cn ON cn.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    ORDER BY atingiu DESC, c.no_cidadao
    """

    def calcular(self) -> ResultadoIndicador:
        return self._calc(self.SQL_RESUMO)
    def detalhar(self) -> list[dict]:
        return query(self.SQL_DETALHE, self._params())


# =============================================================================
# B3 — Taxa de exodontias (quanto MENOR melhor → meta inversa)
# Denominador: total de procedimentos odontológicos no período
# Numerador: exodontias no período
# =============================================================================
class IndicadorB3(_BaseSB):
    codigo = "B3"
    nome = "Taxa de exodontias"
    descricao_numerador = "Exodontias realizadas no período"
    descricao_denominador = "Total de procedimentos odontológicos"
    meta = 8.0
    invertido = True  # quanto MENOR melhor (meta é teto)

    SQL_RESUMO = """
    WITH proced AS (
        SELECT op.co_fat_cidadao_pec, p.ds_proced
        FROM tb_fat_atend_odonto_proced op
        JOIN tb_dim_procedimento p ON p.co_seq_dim_procedimento = op.co_dim_procedimento
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = op.co_dim_tempo
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
    )
    SELECT
      COUNT(*) AS denominador,
      SUM(CASE WHEN UPPER(ds_proced) LIKE '%%EXODONTIA%%' THEN 1 ELSE 0 END) AS numerador
    FROM proced
    """
    SQL_DETALHE = f"""
    WITH ex AS (
        SELECT op.co_fat_cidadao_pec, MAX(t.dt_registro) AS dt_ultima, COUNT(*) AS qt
        FROM tb_fat_atend_odonto_proced op
        JOIN tb_dim_procedimento p ON p.co_seq_dim_procedimento = op.co_dim_procedimento
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = op.co_dim_tempo
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
          AND UPPER(p.ds_proced) LIKE '%%EXODONTIA%%'
        GROUP BY op.co_fat_cidadao_pec
    ),
    gp AS (SELECT co_fat_cidadao_pec FROM ex)
    SELECT {PAC_COLS},
      ex.dt_ultima AS dt_exodontia, ex.qt AS qt_exodontias,
      true AS atingiu,  -- aparecer aqui já é sinal de alerta
      ARRAY[ex.qt || ' exodontia(s) no período'] AS pendencias
    FROM gp
    {PAC_JOINS}
    JOIN ex ON ex.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    ORDER BY ex.qt DESC, c.no_cidadao
    LIMIT 1000
    """

    def calcular(self) -> ResultadoIndicador:
        return self._calc(self.SQL_RESUMO)
    def detalhar(self) -> list[dict]:
        return query(self.SQL_DETALHE, self._params())


# =============================================================================
# B4 — Escovação supervisionada em escolares 6-12
# Denominador: crianças 6-12 cadastradas
# Numerador: dessas que participaram de ação coletiva de escovação
# =============================================================================
class IndicadorB4(_BaseSB):
    codigo = "B4"
    nome = "Escovação supervisionada em escolares (6-12a)"
    descricao_numerador = "Crianças 6-12 com escovação supervisionada no período"
    descricao_denominador = "Crianças 6-12 anos cadastradas"
    meta = 30.0

    SQL_RESUMO = """
    WITH escolares AS (
        SELECT c.co_seq_fat_cidadao_pec AS id
        FROM tb_fat_cidadao_pec c
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        WHERE COALESCE(c.st_faleceu, 0) = 0
          AND (t.dt_registro + INTERVAL '6 years')::date <= %(fim)s ::date
          AND (t.dt_registro + INTERVAL '13 years')::date > %(fim)s ::date
    ),
    escovacao AS (
        SELECT DISTINCT pp.co_fat_cidadao_pec
        FROM tb_fat_atvdd_coletiva_part pp
        JOIN tb_fat_atividade_coletiva a ON a.co_seq_fat_atividade_coletiva = pp.co_fat_atividade_coletiva
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = a.co_dim_tempo
        WHERE a.ds_filtro_pratica_em_saude LIKE '%%|9|%%'
          AND t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
    )
    SELECT COUNT(*) AS denominador,
           SUM(CASE WHEN e.id IN (SELECT co_fat_cidadao_pec FROM escovacao) THEN 1 ELSE 0 END) AS numerador
    FROM escolares e
    """
    SQL_DETALHE = f"""
    WITH escolares AS (
        SELECT c.co_seq_fat_cidadao_pec AS co_fat_cidadao_pec
        FROM tb_fat_cidadao_pec c
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = c.co_dim_tempo_nascimento
        WHERE COALESCE(c.st_faleceu, 0) = 0
          AND (t.dt_registro + INTERVAL '6 years')::date <= %(fim)s ::date
          AND (t.dt_registro + INTERVAL '13 years')::date > %(fim)s ::date
    ),
    esc AS (
        SELECT pp.co_fat_cidadao_pec, MAX(t.dt_registro) AS dt_ultima, COUNT(*) AS qt
        FROM tb_fat_atvdd_coletiva_part pp
        JOIN tb_fat_atividade_coletiva a ON a.co_seq_fat_atividade_coletiva = pp.co_fat_atividade_coletiva
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = a.co_dim_tempo
        WHERE a.ds_filtro_pratica_em_saude LIKE '%%|9|%%'
        GROUP BY pp.co_fat_cidadao_pec
    ),
    gp AS (SELECT * FROM escolares)
    SELECT {PAC_COLS},
      esc.dt_ultima, COALESCE(esc.qt, 0) AS qt_escovacoes,
      (esc.dt_ultima BETWEEN %(ini)s ::date AND %(fim)s ::date) AS atingiu,
      ARRAY_REMOVE(ARRAY[
        CASE WHEN esc.dt_ultima IS NULL THEN 'Nunca participou de escovação supervisionada' END,
        CASE WHEN esc.dt_ultima IS NOT NULL AND esc.dt_ultima < %(ini)s ::date
             THEN 'Última participação em ' || to_char(esc.dt_ultima, 'DD/MM/YYYY') END
      ], NULL) AS pendencias
    FROM gp
    {PAC_JOINS}
    LEFT JOIN esc ON esc.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    ORDER BY atingiu DESC NULLS LAST, c.no_cidadao
    LIMIT 3000
    """

    def calcular(self) -> ResultadoIndicador:
        return self._calc(self.SQL_RESUMO)
    def detalhar(self) -> list[dict]:
        return query(self.SQL_DETALHE, self._params())


# =============================================================================
# B5 — Procedimentos preventivos em saúde bucal
# Numerador: procedimentos preventivos (aplicação tópica de fluor, selante, etc)
# Denominador: total de procedimentos odonto
# =============================================================================
class IndicadorB5(_BaseSB):
    codigo = "B5"
    nome = "Procedimentos preventivos em saúde bucal"
    descricao_numerador = "Procedimentos preventivos (fluor, selante, profilaxia)"
    descricao_denominador = "Total de procedimentos odontológicos"
    meta = 25.0

    SQL_RESUMO = """
    WITH proced AS (
        SELECT p.ds_proced
        FROM tb_fat_atend_odonto_proced op
        JOIN tb_dim_procedimento p ON p.co_seq_dim_procedimento = op.co_dim_procedimento
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = op.co_dim_tempo
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
    )
    SELECT
      COUNT(*) AS denominador,
      SUM(CASE WHEN UPPER(ds_proced) LIKE '%%FLUOR%%'
                 OR UPPER(ds_proced) LIKE '%%SELANT%%'
                 OR UPPER(ds_proced) LIKE '%%PROFILAXIA%%'
                 OR UPPER(ds_proced) LIKE '%%ESCOVA%%'
                 OR UPPER(ds_proced) LIKE '%%PREVENT%%'
             THEN 1 ELSE 0 END) AS numerador
    FROM proced
    """
    SQL_DETALHE = f"""
    WITH prev AS (
        SELECT op.co_fat_cidadao_pec, MAX(t.dt_registro) AS dt_ultima,
               COUNT(*) AS qt, STRING_AGG(DISTINCT p.ds_proced, ' | ') AS procs
        FROM tb_fat_atend_odonto_proced op
        JOIN tb_dim_procedimento p ON p.co_seq_dim_procedimento = op.co_dim_procedimento
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = op.co_dim_tempo
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
          AND (UPPER(p.ds_proced) LIKE '%%FLUOR%%' OR UPPER(p.ds_proced) LIKE '%%SELANT%%'
               OR UPPER(p.ds_proced) LIKE '%%PROFILAXIA%%' OR UPPER(p.ds_proced) LIKE '%%PREVENT%%')
        GROUP BY op.co_fat_cidadao_pec
    ),
    gp AS (SELECT co_fat_cidadao_pec FROM prev)
    SELECT {PAC_COLS},
      prev.dt_ultima, prev.qt, prev.procs AS procedimentos,
      true AS atingiu, ARRAY[]::text[] AS pendencias
    FROM gp
    {PAC_JOINS}
    JOIN prev ON prev.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    ORDER BY prev.qt DESC, c.no_cidadao
    LIMIT 2000
    """

    def calcular(self) -> ResultadoIndicador:
        return self._calc(self.SQL_RESUMO)
    def detalhar(self) -> list[dict]:
        return query(self.SQL_DETALHE, self._params())


# =============================================================================
# B6 — Tratamento Restaurador Atraumático (ART)
# Numerador: procedimento ART realizado
# Denominador: total de procedimentos restauradores
# =============================================================================
class IndicadorB6(_BaseSB):
    codigo = "B6"
    nome = "Tratamento Restaurador Atraumático (ART)"
    descricao_numerador = "Procedimentos ART/TRA realizados"
    descricao_denominador = "Total de procedimentos restauradores"
    meta = 20.0

    SQL_RESUMO = """
    WITH restauracoes AS (
        SELECT p.ds_proced
        FROM tb_fat_atend_odonto_proced op
        JOIN tb_dim_procedimento p ON p.co_seq_dim_procedimento = op.co_dim_procedimento
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = op.co_dim_tempo
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
          AND (UPPER(p.ds_proced) LIKE '%%RESTAURA%%'
               OR UPPER(p.ds_proced) LIKE '%%TRA/ART%%'
               OR UPPER(p.ds_proced) LIKE '%%ATRAUM%%')
    )
    SELECT
      COUNT(*) AS denominador,
      SUM(CASE WHEN UPPER(ds_proced) LIKE '%%ATRAUM%%' OR UPPER(ds_proced) LIKE '%%TRA/ART%%' THEN 1 ELSE 0 END) AS numerador
    FROM restauracoes
    """
    SQL_DETALHE = f"""
    WITH art AS (
        SELECT op.co_fat_cidadao_pec, MAX(t.dt_registro) AS dt_ultima, COUNT(*) AS qt
        FROM tb_fat_atend_odonto_proced op
        JOIN tb_dim_procedimento p ON p.co_seq_dim_procedimento = op.co_dim_procedimento
        JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = op.co_dim_tempo
        WHERE t.dt_registro BETWEEN %(ini)s ::date AND %(fim)s ::date
          AND (UPPER(p.ds_proced) LIKE '%%ATRAUM%%' OR UPPER(p.ds_proced) LIKE '%%TRA/ART%%')
        GROUP BY op.co_fat_cidadao_pec
    ),
    gp AS (SELECT co_fat_cidadao_pec FROM art)
    SELECT {PAC_COLS},
      art.dt_ultima, art.qt,
      true AS atingiu, ARRAY[]::text[] AS pendencias
    FROM gp
    {PAC_JOINS}
    JOIN art ON art.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    ORDER BY art.qt DESC, c.no_cidadao
    """

    def calcular(self) -> ResultadoIndicador:
        return self._calc(self.SQL_RESUMO)
    def detalhar(self) -> list[dict]:
        return query(self.SQL_DETALHE, self._params())
