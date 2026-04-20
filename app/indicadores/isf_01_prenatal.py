"""ISF-1  Pré-natal: 6 consultas + 1ª até 12 semanas.

Critério (NT SAPS/MS — Previne Brasil):
- Denominador: gestantes identificadas com gestação ativa no quadrimestre
- Numerador: com ≥ 6 consultas de pré-natal durante a gestação e 1ª até 12 semanas (≤84 dias da DUM)

Contagem de consultas: qualquer FAI em que
`co_dim_tempo_dum` = DUM da gestação ativa OU `nu_idade_gestacional_semanas IS NOT NULL`.

Status por paciente:
  atingiu       — critérios cumpridos
  pendente      — ainda dá tempo até o parto (DPP ≥ hoje + (6 - qt) * 28 dias) e 1ª consulta ≤ 84d
  nao_alcancou  — puerpério já iniciou OU 1ª consulta tardia OU tempo insuficiente
"""
from __future__ import annotations

from app.db.connection import query
from app.indicadores.base import IndicadorBase, ResultadoIndicador


SQL_DETALHE = """
WITH gestantes_periodo AS (
    -- Critério Previne Brasil: gestação com desfecho (puerpério) no Q. Para
    -- mulheres com múltiplos registros de gestação, escolhemos o mais recente
    -- (DISTINCT ON + ORDER) — resolve o caso onde há registros sobrepostos de
    -- gestações diferentes ou re-edições da ficha com DUM/puerpério distintos.
    SELECT DISTINCT ON (g.co_fat_cidadao_pec)
        g.co_fat_cidadao_pec,
        g.dt_inicio_gestacao AS dt_inicio,
        g.dt_inicio_puerperio::date AS dt_puerperio,
        g.dt_fim_puerperio::date    AS dt_fim_puerperio,
        (g.dt_inicio_gestacao + INTERVAL '280 days')::date AS dpp
    FROM tb_fat_rel_op_gestante g
    JOIN tb_fat_cidadao_pec cp ON cp.co_seq_fat_cidadao_pec = g.co_fat_cidadao_pec
    WHERE g.dt_inicio_puerperio BETWEEN %(ini)s ::date AND %(fim)s ::date
      AND COALESCE(cp.st_faleceu, 0) = 0
      AND cp.co_dim_equipe_vinc > 1
      AND EXISTS (
        SELECT 1 FROM tb_fat_atendimento_individual fai
        JOIN tb_dim_tempo tt ON tt.co_seq_dim_tempo = fai.co_dim_tempo
        WHERE fai.co_fat_cidadao_pec = g.co_fat_cidadao_pec
          AND tt.dt_registro >= g.dt_inicio_gestacao
          AND fai.nu_idade_gestacional_semanas IS NOT NULL
      )
    ORDER BY g.co_fat_cidadao_pec, g.dt_inicio_puerperio DESC, g.dt_inicio_gestacao DESC
),
dum_dim AS (
    SELECT gp.co_fat_cidadao_pec, dt.co_seq_dim_tempo AS co_dim_dum
    FROM gestantes_periodo gp
    JOIN tb_dim_tempo dt ON dt.dt_registro = gp.dt_inicio
),
consultas AS (
    -- Uma "consulta de pré-natal" é uma FAI:
    --   * com IG preenchida OU
    --   * com DUM igual à da gestação OU
    --   * feita por médico (CBO 2251*) ou enfermeiro (CBO 2235*) durante a gestação
    -- Contamos DISTINCT por dia (2 atendimentos no mesmo dia = 1 consulta)
    SELECT DISTINCT
        gp.co_fat_cidadao_pec, gp.dt_inicio, t.dt_registro AS dt_atend
    FROM gestantes_periodo gp
    LEFT JOIN dum_dim dd ON dd.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    JOIN tb_fat_atendimento_individual fai ON fai.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
    JOIN tb_dim_cbo cbo ON cbo.co_seq_dim_cbo = fai.co_dim_cbo_1
    WHERE t.dt_registro BETWEEN gp.dt_inicio
                            AND LEAST(COALESCE(gp.dt_puerperio, (%(fim)s ::date + INTERVAL '40 days')::date), %(fim)s ::date)
      AND (
           fai.nu_idade_gestacional_semanas IS NOT NULL
        OR fai.co_dim_tempo_dum = dd.co_dim_dum
        OR (cbo.nu_cbo LIKE '2251%%' OR cbo.nu_cbo LIKE '2235%%')
      )
),
ag AS (
    SELECT co_fat_cidadao_pec, dt_inicio,
           COUNT(*) AS qt, MIN(dt_atend) AS primeira
    FROM consultas GROUP BY co_fat_cidadao_pec, dt_inicio
)
SELECT
    gp.co_fat_cidadao_pec AS id,
    c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
    c.nu_telefone_celular AS telefone,
    tn.dt_registro AS dt_nascimento,
    eq.no_equipe, eq.nu_ine,
    us.no_unidade_saude, us.nu_cnes,
    gp.dt_inicio AS dt_inicio_gestacao,
    gp.dt_puerperio AS dt_inicio_puerperio,
    gp.dpp AS dt_dpp,
    COALESCE(ag.qt, 0) AS qt_consultas,
    ag.primeira AS primeira_consulta,
    (ag.primeira - gp.dt_inicio) AS dias_ate_primeira,
    (COALESCE(ag.qt, 0) >= 6
     AND ag.primeira IS NOT NULL
     AND (ag.primeira - gp.dt_inicio) <= 84) AS atingiu,
    COALESCE(gp.dt_puerperio, gp.dpp) AS deadline,
    (COALESCE(gp.dt_puerperio, gp.dpp) - CURRENT_DATE) AS dias_ate_deadline,
    GREATEST(0, 6 - COALESCE(ag.qt, 0)) AS consultas_faltam,
    CASE
        WHEN COALESCE(ag.qt, 0) >= 6
             AND ag.primeira IS NOT NULL
             AND (ag.primeira - gp.dt_inicio) <= 84
          THEN 'atingiu'
        WHEN gp.dt_puerperio IS NOT NULL AND gp.dt_puerperio <= CURRENT_DATE
          THEN 'nao_alcancou'
        WHEN ag.primeira IS NOT NULL AND (ag.primeira - gp.dt_inicio) > 84
          THEN 'nao_alcancou'
        WHEN ag.primeira IS NULL AND (CURRENT_DATE - gp.dt_inicio) > 84
          THEN 'nao_alcancou'
        WHEN (6 - COALESCE(ag.qt, 0)) * 7 > (COALESCE(gp.dt_puerperio, gp.dpp) - CURRENT_DATE)
          THEN 'nao_alcancou'
        ELSE 'pendente'
    END AS status,
    ARRAY_REMOVE(ARRAY[
        CASE WHEN ag.primeira IS NULL AND (CURRENT_DATE - gp.dt_inicio) <= 84
             THEN 'Sem 1ª consulta — ainda há tempo (IG < 12 sem)' END,
        CASE WHEN ag.primeira IS NULL AND (CURRENT_DATE - gp.dt_inicio) > 84
             THEN 'Nunca compareceu ao pré-natal e passou da 12ª semana' END,
        CASE WHEN ag.primeira IS NOT NULL AND (ag.primeira - gp.dt_inicio) > 84
             THEN '1ª consulta tardia: ' || ((ag.primeira - gp.dt_inicio)/7) || ' sem (>12)' END,
        CASE WHEN COALESCE(ag.qt, 0) < 6 AND ag.primeira IS NOT NULL
             THEN 'Faltam ' || (6 - COALESCE(ag.qt,0)) || ' consulta(s) até ' ||
                  TO_CHAR(COALESCE(gp.dt_puerperio, gp.dpp), 'DD/MM/YYYY') END,
        CASE WHEN (6 - COALESCE(ag.qt, 0)) * 7 > (COALESCE(gp.dt_puerperio, gp.dpp) - CURRENT_DATE)
              AND COALESCE(ag.qt, 0) < 6
             THEN 'Tempo insuficiente até o parto para completar as ' || (6 - COALESCE(ag.qt,0)) || ' consultas restantes' END
    ], NULL) AS pendencias
FROM gestantes_periodo gp
LEFT JOIN tb_fat_cidadao_pec  c  ON c.co_seq_fat_cidadao_pec = gp.co_fat_cidadao_pec
LEFT JOIN tb_dim_tempo        tn ON tn.co_seq_dim_tempo      = c.co_dim_tempo_nascimento
LEFT JOIN tb_dim_equipe       eq ON eq.co_seq_dim_equipe     = c.co_dim_equipe_vinc
LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
LEFT JOIN ag ON ag.co_fat_cidadao_pec = gp.co_fat_cidadao_pec AND ag.dt_inicio = gp.dt_inicio
ORDER BY
  CASE
    WHEN (COALESCE(ag.qt, 0) >= 6 AND ag.primeira IS NOT NULL AND (ag.primeira - gp.dt_inicio) <= 84) THEN 1
    WHEN (gp.dt_puerperio IS NOT NULL AND gp.dt_puerperio <= CURRENT_DATE) THEN 3
    WHEN (ag.primeira IS NOT NULL AND (ag.primeira - gp.dt_inicio) > 84) THEN 3
    WHEN (ag.primeira IS NULL AND (CURRENT_DATE - gp.dt_inicio) > 84) THEN 3
    WHEN ((6 - COALESCE(ag.qt, 0)) * 28 > (COALESCE(gp.dt_puerperio, gp.dpp) - CURRENT_DATE)) THEN 3
    ELSE 2
  END,
  c.no_cidadao
"""


SQL_RESUMO = """
WITH gp AS (
    SELECT DISTINCT ON (g.co_fat_cidadao_pec)
        g.co_fat_cidadao_pec,
        g.dt_inicio_gestacao AS dt_inicio,
        g.dt_inicio_puerperio::date AS dt_puerperio
    FROM tb_fat_rel_op_gestante g
    JOIN tb_fat_cidadao_pec cp ON cp.co_seq_fat_cidadao_pec = g.co_fat_cidadao_pec
    WHERE g.dt_inicio_puerperio BETWEEN %(ini)s ::date AND %(fim)s ::date
      AND COALESCE(cp.st_faleceu, 0) = 0
      AND cp.co_dim_equipe_vinc > 1
      AND EXISTS (
        SELECT 1 FROM tb_fat_atendimento_individual fai
        JOIN tb_dim_tempo tt ON tt.co_seq_dim_tempo = fai.co_dim_tempo
        WHERE fai.co_fat_cidadao_pec = g.co_fat_cidadao_pec
          AND tt.dt_registro >= g.dt_inicio_gestacao
          AND fai.nu_idade_gestacional_semanas IS NOT NULL
      )
    ORDER BY g.co_fat_cidadao_pec, g.dt_inicio_puerperio DESC, g.dt_inicio_gestacao DESC
),
dum_dim AS (
    SELECT gp.co_fat_cidadao_pec, dt.co_seq_dim_tempo AS co_dim_dum
    FROM gp
    JOIN tb_dim_tempo dt ON dt.dt_registro = gp.dt_inicio
),
consultas AS (
    SELECT DISTINCT gp.co_fat_cidadao_pec, t.dt_registro AS dt_atend
    FROM gp
    LEFT JOIN dum_dim dd ON dd.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    JOIN tb_fat_atendimento_individual fai ON fai.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
    JOIN tb_dim_cbo cbo ON cbo.co_seq_dim_cbo = fai.co_dim_cbo_1
    WHERE t.dt_registro BETWEEN gp.dt_inicio
                            AND LEAST(COALESCE(gp.dt_puerperio, (%(fim)s ::date + INTERVAL '40 days')::date), %(fim)s ::date)
      AND (
           fai.nu_idade_gestacional_semanas IS NOT NULL
        OR fai.co_dim_tempo_dum = dd.co_dim_dum
        OR (cbo.nu_cbo LIKE '2251%%' OR cbo.nu_cbo LIKE '2235%%')
      )
),
ag AS (
    SELECT co_fat_cidadao_pec, COUNT(*) AS qt, MIN(dt_atend) AS primeira
    FROM consultas GROUP BY co_fat_cidadao_pec
)
SELECT
    COUNT(*) AS denominador,
    SUM(CASE WHEN COALESCE(ag.qt, 0) >= 6
                   AND ag.primeira IS NOT NULL
                   AND (ag.primeira - gp.dt_inicio) <= 84
             THEN 1 ELSE 0 END) AS numerador
FROM gp LEFT JOIN ag USING (co_fat_cidadao_pec)
"""


class IndicadorISF01(IndicadorBase):
    codigo = "ISF-01"
    componente = 'ISF'
    bloco = 'ISF'
    nome = "Pré-natal: 6 consultas + 1ª até 12 semanas"
    descricao_numerador = "Gestantes com ≥6 consultas de pré-natal e 1ª consulta até 12 semanas"
    descricao_denominador = "Gestantes identificadas pela APS no quadrimestre"
    meta = 45.0
    nota_tecnica = "NT SAPS/MS — Previne Brasil"

    def calcular(self) -> ResultadoIndicador:
        ini, fim = self.periodo
        rows = query(SQL_RESUMO, {"ini": ini, "fim": fim})
        row = rows[0] if rows else {"denominador": 0, "numerador": 0}
        return ResultadoIndicador(
            codigo=self.codigo, nome=self.nome, ano=self.ano, quadrimestre=self.quadrimestre,
            numerador=int(row["numerador"] or 0), denominador=int(row["denominador"] or 0),
            componente=self.componente, bloco=self.bloco, invertido=self.invertido,
            meta=self.meta, nota_tecnica=self.nota_tecnica,
        )

    def detalhar(self) -> list[dict]:
        ini, fim = self.periodo
        return query(SQL_DETALHE, {"ini": ini, "fim": fim})
