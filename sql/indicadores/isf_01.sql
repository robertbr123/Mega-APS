-- ISF-1  Pré-natal: 6 consultas + 1ª até 12 semanas
-- Parâmetros: %(ini)s, %(fim)s = datas do quadrimestre.
--
-- Denominador : gestantes identificadas com gestação ativa no quadrimestre
--               (tb_fat_rel_op_gestante).
-- Numerador   : dessas, com ≥6 FAI de pré-natal durante a gestação
--               e 1ª consulta até 84 dias após DUM.
-- Uma "FAI de pré-natal" é um registro em tb_fat_atendimento_individual com
-- nu_idade_gestacional_semanas IS NOT NULL (campo só é preenchido em consulta
-- de pré-natal por médico ou enfermeiro — a própria ficha CDS exige CBO).

WITH gestantes_periodo AS (
    SELECT
        g.co_fat_cidadao_pec,
        MIN(g.dt_inicio_gestacao) AS dt_inicio,
        MAX(COALESCE(g.dt_inicio_puerperio, %(fim)s ::date + INTERVAL '300 days'))::date AS dt_fim
    FROM tb_fat_rel_op_gestante g
    WHERE g.dt_inicio_gestacao <= %(fim)s ::date
      AND (g.dt_inicio_puerperio IS NULL OR g.dt_inicio_puerperio > %(ini)s ::date)
    GROUP BY g.co_fat_cidadao_pec
),
consultas AS (
    SELECT DISTINCT
        gp.co_fat_cidadao_pec,
        gp.dt_inicio,
        t.dt_registro AS dt_atend
    FROM gestantes_periodo gp
    JOIN tb_fat_atendimento_individual fai ON fai.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
    JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
    WHERE fai.nu_idade_gestacional_semanas IS NOT NULL
      AND t.dt_registro BETWEEN gp.dt_inicio AND LEAST(gp.dt_fim, %(fim)s ::date)
),
agregado AS (
    SELECT co_fat_cidadao_pec, dt_inicio,
           COUNT(*) AS qt_consultas,
           MIN(dt_atend) AS primeira,
           (MIN(dt_atend) - dt_inicio) AS dias_ate_primeira
    FROM consultas
    GROUP BY co_fat_cidadao_pec, dt_inicio
),
resultado AS (
    SELECT
        gp.co_fat_cidadao_pec,
        COALESCE(a.qt_consultas, 0) AS qt_consultas,
        a.primeira, a.dias_ate_primeira,
        (COALESCE(a.qt_consultas, 0) >= 6
         AND a.primeira IS NOT NULL
         AND a.dias_ate_primeira <= 84) AS atingiu
    FROM gestantes_periodo gp
    LEFT JOIN agregado a ON a.co_fat_cidadao_pec = gp.co_fat_cidadao_pec
)
SELECT
    COUNT(*)                                  AS denominador,
    SUM(CASE WHEN atingiu THEN 1 ELSE 0 END)  AS numerador
FROM resultado;
