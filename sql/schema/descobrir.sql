-- Lista tabelas do schema public relevantes ao e-SUS APS
-- Uso: \i descobrir.sql   (psql)   ou via script Python

SELECT
    t.table_name                                                                AS tabela,
    (SELECT reltuples::bigint FROM pg_class WHERE relname = t.table_name)       AS linhas_aprox,
    obj_description(('public.' || t.table_name)::regclass, 'pg_class')          AS comentario
FROM information_schema.tables t
WHERE t.table_schema = 'public'
  AND t.table_type = 'BASE TABLE'
  AND (
        t.table_name LIKE 'tb_cidadao%'
     OR t.table_name LIKE 'tb_cds_%'
     OR t.table_name LIKE 'tb_prontuario%'
     OR t.table_name LIKE 'tb_atend%'
     OR t.table_name LIKE 'tb_unidade%'
     OR t.table_name LIKE 'tb_equipe%'
     OR t.table_name LIKE 'tb_prof%'
     OR t.table_name LIKE 'tb_ciap%'
     OR t.table_name LIKE 'tb_cid%'
     OR t.table_name LIKE 'tb_proced%'
     OR t.table_name LIKE 'tb_pre_natal%'
     OR t.table_name LIKE 'tb_consulta%'
     OR t.table_name LIKE 'tl_cds_%'
  )
ORDER BY t.table_name;
