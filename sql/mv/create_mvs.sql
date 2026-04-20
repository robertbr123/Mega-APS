-- Views materializadas (schema mega_aps) para acelerar consultas frequentes.
-- Rode como SUPERUSER ou dono do banco 'esus'. Seguro: não altera nada do e-SUS.

CREATE SCHEMA IF NOT EXISTS mega_aps;

-- 1. Gestantes enriquecidas
DROP MATERIALIZED VIEW IF EXISTS mega_aps.mv_gestantes CASCADE;
CREATE MATERIALIZED VIEW mega_aps.mv_gestantes AS
SELECT
    g.co_fat_cidadao_pec,
    c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
    c.nu_telefone_celular AS telefone,
    tn.dt_registro AS dt_nascimento,
    eq.no_equipe, eq.nu_ine,
    us.no_unidade_saude, us.nu_cnes,
    g.dt_inicio_gestacao, g.dt_inicio_puerperio, g.dt_fim_puerperio,
    g.dt_fai_dum, g.dt_ultima_fai_pre_natal, g.dt_fao_ultimo,
    g.nu_idade_gestacional,
    g.st_solicitacao_vdrl, g.st_avaliacao_vdrl
FROM tb_fat_rel_op_gestante g
LEFT JOIN tb_fat_cidadao_pec c  ON c.co_seq_fat_cidadao_pec = g.co_fat_cidadao_pec
LEFT JOIN tb_dim_tempo      tn ON tn.co_seq_dim_tempo = c.co_dim_tempo_nascimento
LEFT JOIN tb_dim_equipe     eq ON eq.co_seq_dim_equipe = c.co_dim_equipe_vinc
LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc;

CREATE INDEX IF NOT EXISTS idx_mv_gestantes_ini ON mega_aps.mv_gestantes (dt_inicio_gestacao);
CREATE INDEX IF NOT EXISTS idx_mv_gestantes_puer ON mega_aps.mv_gestantes (dt_inicio_puerperio);
CREATE INDEX IF NOT EXISTS idx_mv_gestantes_cid ON mega_aps.mv_gestantes (co_fat_cidadao_pec);
CREATE INDEX IF NOT EXISTS idx_mv_gestantes_ine ON mega_aps.mv_gestantes (nu_ine);
CREATE INDEX IF NOT EXISTS idx_mv_gestantes_cnes ON mega_aps.mv_gestantes (nu_cnes);


-- 2. HAS / DM
DROP MATERIALIZED VIEW IF EXISTS mega_aps.mv_risco_cardio CASCADE;
CREATE MATERIALIZED VIEW mega_aps.mv_risco_cardio AS
SELECT
    r.co_fat_cidadao_pec,
    c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
    c.nu_telefone_celular AS telefone,
    tn.dt_registro AS dt_nascimento,
    eq.no_equipe, eq.nu_ine,
    us.no_unidade_saude, us.nu_cnes,
    (r.dt_hiprtnsao_arterial_fci_sim IS NOT NULL OR r.dt_hipertensao_arterial_fai IS NOT NULL) AS has,
    (r.dt_diabetes_fci_sim IS NOT NULL OR r.dt_diabetes_fai IS NOT NULL) AS dm,
    r.st_risco_cardio,
    r.dt_atend_individual AS dt_ultima_fai,
    r.dt_atend_odonto     AS dt_ultima_odonto
FROM tb_fat_rel_op_risco_cardio r
LEFT JOIN tb_fat_cidadao_pec c  ON c.co_seq_fat_cidadao_pec = r.co_fat_cidadao_pec
LEFT JOIN tb_dim_tempo      tn ON tn.co_seq_dim_tempo = c.co_dim_tempo_nascimento
LEFT JOIN tb_dim_equipe     eq ON eq.co_seq_dim_equipe = c.co_dim_equipe_vinc
LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc;

CREATE INDEX IF NOT EXISTS idx_mv_rc_cid  ON mega_aps.mv_risco_cardio (co_fat_cidadao_pec);
CREATE INDEX IF NOT EXISTS idx_mv_rc_ine  ON mega_aps.mv_risco_cardio (nu_ine);
CREATE INDEX IF NOT EXISTS idx_mv_rc_cnes ON mega_aps.mv_risco_cardio (nu_cnes);
CREATE INDEX IF NOT EXISTS idx_mv_rc_has  ON mega_aps.mv_risco_cardio (has);
CREATE INDEX IF NOT EXISTS idx_mv_rc_dm   ON mega_aps.mv_risco_cardio (dm);


-- 3. Crianças
DROP MATERIALIZED VIEW IF EXISTS mega_aps.mv_criancas CASCADE;
CREATE MATERIALIZED VIEW mega_aps.mv_criancas AS
SELECT
    rc.co_fat_cidadao_pec,
    c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
    c.nu_telefone_celular AS telefone,
    tn.dt_registro AS dt_nascimento,
    eq.no_equipe, eq.nu_ine,
    us.no_unidade_saude, us.nu_cnes,
    rc.st_vacina_em_dia,
    rc.st_teste_pezinho, rc.st_teste_orelhinha, rc.st_teste_olhinho,
    rc.dt_atend_odonto, rc.dt_atend_puericultura, rc.dt_1_consulta_puericultura,
    rc.dt_ultima_visita_domiciliar
FROM tb_fat_rel_op_crianca rc
LEFT JOIN tb_fat_cidadao_pec c  ON c.co_seq_fat_cidadao_pec = rc.co_fat_cidadao_pec
LEFT JOIN tb_dim_tempo      tn ON tn.co_seq_dim_tempo = c.co_dim_tempo_nascimento
LEFT JOIN tb_dim_equipe     eq ON eq.co_seq_dim_equipe = c.co_dim_equipe_vinc
LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc;

CREATE INDEX IF NOT EXISTS idx_mv_cri_cid  ON mega_aps.mv_criancas (co_fat_cidadao_pec);
CREATE INDEX IF NOT EXISTS idx_mv_cri_nasc ON mega_aps.mv_criancas (dt_nascimento);
CREATE INDEX IF NOT EXISTS idx_mv_cri_ine  ON mega_aps.mv_criancas (nu_ine);


-- 4. Última FAI por cidadão (usado por C1, V2, ISF-06)
DROP MATERIALIZED VIEW IF EXISTS mega_aps.mv_ultima_fai CASCADE;
CREATE MATERIALIZED VIEW mega_aps.mv_ultima_fai AS
SELECT
    fai.co_fat_cidadao_pec,
    MAX(t.dt_registro) AS dt_ultima
FROM tb_fat_atendimento_individual fai
JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = fai.co_dim_tempo
WHERE fai.co_fat_cidadao_pec IS NOT NULL
GROUP BY fai.co_fat_cidadao_pec;

CREATE INDEX IF NOT EXISTS idx_mv_ufai_cid ON mega_aps.mv_ultima_fai (co_fat_cidadao_pec);
