"""Debug ISF-02: verifica quais procedimentos HIV estão no banco."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.db.connection import query

# 1. Todos procedimentos com 'HIV' no banco
print("=== Procedimentos com HIV ===")
procs = query("""
SELECT DISTINCT 
    pa.ds_proced AS proc_avaliado,
    pa.nu_proced AS cod_avaliado,
    ps.ds_proced AS proc_solicitado,
    ps.nu_proced AS cod_solicitado
FROM tb_fat_atd_ind_procedimentos pr
LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
WHERE UPPER(COALESCE(pa.ds_proced,'')) LIKE %(k)s
   OR UPPER(COALESCE(ps.ds_proced,'')) LIKE %(k)s
LIMIT 30
""", {"k": "%HIV%"})
for p in procs:
    print(f"  AVALIADO:   {p['cod_avaliado']} - {p['proc_avaliado']}")
    print(f"  SOLICITADO: {p['cod_solicitado']} - {p['proc_solicitado']}")
    print()

# 2. Busca Antônia
print("\n=== Antônia - gestações ===")
gest = query("""
SELECT g.co_fat_cidadao_pec, c.no_cidadao, 
       g.dt_inicio_gestacao, g.dt_inicio_puerperio,
       g.st_solicitacao_vdrl, g.st_avaliacao_vdrl
FROM tb_fat_rel_op_gestante g
JOIN tb_fat_cidadao_pec c ON c.co_seq_fat_cidadao_pec = g.co_fat_cidadao_pec
WHERE UPPER(c.no_cidadao) LIKE %(n)s
ORDER BY g.dt_inicio_puerperio DESC
""", {"n": "%ANTONIA%PINHEIRO%"})
for g in gest:
    print(f"  {g['no_cidadao']} | cid={g['co_fat_cidadao_pec']} | gesto={g['dt_inicio_gestacao']} | puerp={g['dt_inicio_puerperio']}")
    print(f"  vdrl_sol={g['st_solicitacao_vdrl']} | vdrl_aval={g['st_avaliacao_vdrl']}")

    # Procedimentos HIV desta cidadã
    procs2 = query("""
    SELECT pr.co_fat_cidadao_pec, t.dt_registro,
           pa.ds_proced AS proc_avaliado, pa.nu_proced AS cod_avaliado,
           ps.ds_proced AS proc_solicitado, ps.nu_proced AS cod_solicitado
    FROM tb_fat_atd_ind_procedimentos pr
    LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
    LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
    JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = pr.co_dim_tempo
    WHERE pr.co_fat_cidadao_pec = %(cid)s
      AND (UPPER(COALESCE(pa.ds_proced,'')) LIKE %(k)s OR UPPER(COALESCE(ps.ds_proced,'')) LIKE %(k)s)
    """, {"cid": g["co_fat_cidadao_pec"], "k": "%HIV%"})
    if procs2:
        print("  PROCS HIV encontrados:")
        for p in procs2:
            print(f"    {p['dt_registro']} | AV: {p['cod_avaliado']} {p['proc_avaliado']} | SOL: {p['cod_solicitado']} {p['proc_solicitado']}")
    else:
        print("  Nenhum proc HIV encontrado")
    print()

# 3. Todos procedimentos desta cidadã durante a gestação
if gest:
    cid = gest[0]["co_fat_cidadao_pec"]
    ini = gest[0]["dt_inicio_gestacao"]
    fim = gest[0]["dt_inicio_puerperio"]
    print(f"\n=== Todos procedimentos de {gest[0]['no_cidadao']} entre {ini} e {fim} ===")
    todos = query("""
    SELECT t.dt_registro,
           pa.ds_proced AS proc_avaliado, pa.nu_proced AS cod_avaliado,
           ps.ds_proced AS proc_solicitado, ps.nu_proced AS cod_solicitado
    FROM tb_fat_atd_ind_procedimentos pr
    LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
    LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
    JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = pr.co_dim_tempo
    WHERE pr.co_fat_cidadao_pec = %(cid)s
      AND t.dt_registro BETWEEN %(ini)s AND %(fim)s
    ORDER BY t.dt_registro
    """, {"cid": cid, "ini": ini, "fim": fim})
    for p in todos:
        print(f"  {p['dt_registro']} | AV: {p['cod_avaliado']} {p['proc_avaliado']} | SOL: {p['cod_solicitado']} {p['proc_solicitado']}")
