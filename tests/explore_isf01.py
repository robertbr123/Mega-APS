"""Debug: distribuição de consultas + primeira consulta por gestante em Q1-2026."""
from app.db.connection import query

SQL = """
WITH gp AS (
  SELECT g.co_fat_cidadao_pec,
         c.no_cidadao,
         MIN(g.dt_inicio_gestacao) AS dt_inicio,
         MAX(COALESCE(g.dt_inicio_puerperio, DATE '2027-01-01'))::date AS dt_fim
  FROM tb_fat_rel_op_gestante g
  JOIN tb_fat_cidadao_pec c ON c.co_seq_fat_cidadao_pec = g.co_fat_cidadao_pec
  WHERE g.dt_inicio_gestacao <= DATE '2026-04-30'
    AND (g.dt_inicio_puerperio IS NULL OR g.dt_inicio_puerperio > DATE '2026-01-01')
  GROUP BY g.co_fat_cidadao_pec, c.no_cidadao
),
cons AS (
  SELECT gp.co_fat_cidadao_pec, gp.no_cidadao, gp.dt_inicio,
         t.dt_registro AS dt_atend
  FROM gp
  JOIN tb_fat_atendimento_individual fai ON fai.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
  JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
  WHERE fai.nu_idade_gestacional_semanas IS NOT NULL
    AND t.dt_registro BETWEEN gp.dt_inicio AND LEAST(gp.dt_fim, DATE '2026-04-30')
),
ag AS (
  SELECT co_fat_cidadao_pec, no_cidadao, dt_inicio,
         COUNT(DISTINCT dt_atend) AS qt,
         MIN(dt_atend) AS primeira,
         (MIN(dt_atend) - dt_inicio) AS dias_ate_primeira
  FROM cons GROUP BY co_fat_cidadao_pec, no_cidadao, dt_inicio
)
SELECT qt_consultas_bucket, total FROM (
  SELECT CASE
    WHEN COALESCE(qt,0)=0 THEN '0'
    WHEN qt BETWEEN 1 AND 2 THEN '1-2'
    WHEN qt BETWEEN 3 AND 5 THEN '3-5'
    WHEN qt = 6 THEN '6'
    ELSE '7+'
  END AS qt_consultas_bucket, COUNT(*) AS total,
  MIN(CASE qt WHEN 0 THEN 9 WHEN 1 THEN 1 WHEN 2 THEN 1 WHEN 3 THEN 2 ELSE CASE WHEN qt>=6 THEN 4 ELSE 3 END END) AS ord
  FROM gp LEFT JOIN ag USING (co_fat_cidadao_pec, dt_inicio)
  GROUP BY 1
) x ORDER BY ord;
"""

SQL2 = """
WITH gp AS (
  SELECT g.co_fat_cidadao_pec, MIN(g.dt_inicio_gestacao) AS dt_inicio,
         MAX(COALESCE(g.dt_inicio_puerperio, DATE '2027-01-01'))::date AS dt_fim
  FROM tb_fat_rel_op_gestante g
  WHERE g.dt_inicio_gestacao <= DATE '2026-04-30'
    AND (g.dt_inicio_puerperio IS NULL OR g.dt_inicio_puerperio > DATE '2026-01-01')
  GROUP BY g.co_fat_cidadao_pec
),
cons AS (
  SELECT DISTINCT gp.co_fat_cidadao_pec, gp.dt_inicio, t.dt_registro AS dt_atend
  FROM gp
  JOIN tb_fat_atendimento_individual fai ON fai.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
  JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
  WHERE fai.nu_idade_gestacional_semanas IS NOT NULL
    AND t.dt_registro BETWEEN gp.dt_inicio AND LEAST(gp.dt_fim, DATE '2026-04-30')
),
ag AS (
  SELECT co_fat_cidadao_pec, dt_inicio,
         COUNT(*) AS qt, MIN(dt_atend) AS primeira,
         (MIN(dt_atend) - dt_inicio) AS dias
  FROM cons GROUP BY co_fat_cidadao_pec, dt_inicio
)
SELECT
  COUNT(*) FILTER (WHERE COALESCE(qt,0) >= 6) AS com_6_mais,
  COUNT(*) FILTER (WHERE primeira IS NOT NULL AND dias <= 84) AS precoce,
  COUNT(*) FILTER (WHERE COALESCE(qt,0) >= 6 AND dias <= 84) AS ambos,
  COUNT(*) AS total_gestantes
FROM gp LEFT JOIN ag USING (co_fat_cidadao_pec, dt_inicio);
"""

if __name__ == "__main__":
    print("Distribuição:")
    for row in query(SQL):
        print(" ", row)
    print("\nRegras individuais:")
    for row in query(SQL2):
        print(" ", row)
