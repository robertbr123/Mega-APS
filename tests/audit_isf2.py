"""Auditoria completa dos 7 indicadores ISF - parte 2."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app.db.connection import query

# Verificar schema das views do e-SUS
print("=== Views lista_nominal ===")
r = query("""
SELECT table_schema, table_name, table_type
FROM information_schema.tables
WHERE table_name IN ('lista_nominal_citopatologico', 'lista_nominal_hipertensos',
                     'lista_nominal_diabetes')
""")
for row in r: print(f"  {row['table_schema']}.{row['table_name']} ({row['table_type']})")

# Verificar colunas dessas views via pg_attribute
print("\n=== Colunas lista_nominal_hipertensos ===")
r2 = query("""
SELECT a.attname AS column_name, pg_catalog.format_type(a.atttypid, a.atttypmod) AS data_type
FROM pg_catalog.pg_attribute a
JOIN pg_catalog.pg_class c ON c.oid = a.attrelid
WHERE c.relname = 'lista_nominal_hipertensos'
  AND a.attnum > 0
  AND NOT a.attisdropped
ORDER BY a.attnum
""")
for c in r2: print(f"  {c['column_name']:50s} {c['data_type']}")

print("\n=== Colunas lista_nominal_citopatologico ===")
r3 = query("""
SELECT a.attname AS column_name, pg_catalog.format_type(a.atttypid, a.atttypmod) AS data_type
FROM pg_catalog.pg_attribute a
JOIN pg_catalog.pg_class c ON c.oid = a.attrelid
WHERE c.relname = 'lista_nominal_citopatologico'
  AND a.attnum > 0
  AND NOT a.attisdropped
ORDER BY a.attnum
""")
for c in r3: print(f"  {c['column_name']:50s} {c['data_type']}")

# Verificar se tb_fat_rel_op_gestante tem múltiplas linhas para mesma cidadã
print("\n=== Múltiplas linhas por cidadã em tb_fat_rel_op_gestante ===")
r4 = query("""
SELECT co_fat_cidadao_pec, COUNT(*) as qt
FROM tb_fat_rel_op_gestante
GROUP BY co_fat_cidadao_pec
HAVING COUNT(*) > 1
ORDER BY qt DESC
LIMIT 5
""")
print(f"  Cidadãs com mais de 1 linha: {len(r4)}")
for row in r4:
    print(f"  cidadao={row['co_fat_cidadao_pec']} | linhas={row['qt']}")

# Verificar se vacinas têm dt_inicial_atendimento preenchida
print("\n=== Amostra de dt_inicial_atendimento em tb_fat_vacinacao ===")
r5 = query("""
SELECT dt_inicial_atendimento, ds_filtro_imunobiologico
FROM tb_fat_vacinacao
WHERE ds_filtro_imunobiologico LIKE '%|42|%' OR ds_filtro_imunobiologico LIKE '%|22|%'
ORDER BY dt_inicial_atendimento DESC
LIMIT 5
""")
for row in r5: print(f"  {row['dt_inicial_atendimento']} | {row['ds_filtro_imunobiologico'][:60]}")
