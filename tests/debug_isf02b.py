"""Debug ISF-02: verifica procedimentos HIV no banco."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app.db.connection import query

# 1. Procedimentos com HIV no banco
print("=== Procedimentos com HIV no banco ===")
procs = query("""
SELECT DISTINCT pa.co_proced AS cod_av, pa.ds_proced AS ds_av,
                ps.co_proced AS cod_sol, ps.ds_proced AS ds_sol
FROM tb_fat_atd_ind_procedimentos pr
LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
WHERE UPPER(COALESCE(pa.ds_proced,'')) LIKE %(k)s
   OR UPPER(COALESCE(ps.ds_proced,'')) LIKE %(k)s
LIMIT 30
""", {"k": "%HIV%"})
for p in procs:
    print(f"  AV:  {p['cod_av']} - {p['ds_av']}")
    print(f"  SOL: {p['cod_sol']} - {p['ds_sol']}")
    print()

# 2. Busca Antônia - todas variações do nome
print("\n=== Busca Antônia Pinheiro ===")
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
    cid = g['co_fat_cidadao_pec']
    print(f"  {g['no_cidadao']} | cid={cid}")
    print(f"  gestacao={g['dt_inicio_gestacao']} | puerperio={g['dt_inicio_puerperio']}")
    print(f"  vdrl_sol={g['st_solicitacao_vdrl']} | vdrl_aval={g['st_avaliacao_vdrl']}")

    # Todos os procedimentos dela
    todos = query("""
    SELECT t.dt_registro, pa.co_proced AS cod_av, pa.ds_proced AS ds_av,
           ps.co_proced AS cod_sol, ps.ds_proced AS ds_sol
    FROM tb_fat_atd_ind_procedimentos pr
    LEFT JOIN tb_dim_procedimento pa ON pa.co_seq_dim_procedimento = pr.co_dim_procedimento_avaliado
    LEFT JOIN tb_dim_procedimento ps ON ps.co_seq_dim_procedimento = pr.co_dim_procedimento_solicitado
    JOIN tb_dim_tempo t ON t.co_seq_dim_tempo = pr.co_dim_tempo
    WHERE pr.co_fat_cidadao_pec = %(cid)s
    ORDER BY t.dt_registro
    """, {"cid": cid})
    print(f"  Total procedimentos: {len(todos)}")
    for p in todos:
        hiv_av  = "HIV" in (p['ds_av'] or "").upper()
        hiv_sol = "HIV" in (p['ds_sol'] or "").upper()
        flag = " <<< HIV MATCH" if (hiv_av or hiv_sol) else ""
        print(f"    {p['dt_registro']} | AV: {p['cod_av']} {p['ds_av']} | SOL: {p['cod_sol']} {p['ds_sol']}{flag}")
    print()
