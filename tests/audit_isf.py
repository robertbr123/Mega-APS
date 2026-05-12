"""Auditoria completa dos 7 indicadores ISF."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app.db.connection import query

def cols(table):
    r = query(
        "SELECT column_name, data_type FROM information_schema.columns "
        "WHERE table_schema='public' AND table_name=%s ORDER BY ordinal_position",
        (table,)
    )
    return r

for t in ["tb_fat_vacinacao", "lista_nominal_hipertensos", "lista_nominal_citopatologico",
          "tb_fat_rel_op_gestante", "tb_fat_rel_op_risco_cardio", "tb_fat_atd_ind_exames"]:
    rows = cols(t)
    print(f"\n=== {t} ({len(rows)} colunas) ===")
    for c in rows:
        print(f"  {c['column_name']:50s} {c['data_type']}")
