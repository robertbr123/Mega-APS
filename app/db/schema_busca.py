"""Busca rápida no schema por padrão de nome — ajuda a descobrir tabelas novas."""
from __future__ import annotations

import sys

from app.db.connection import query

SQL = """
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
  AND table_type = 'BASE TABLE'
  AND table_name ILIKE %s
ORDER BY table_name
"""

SQL_COLS = """
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'public' AND table_name = %s
ORDER BY ordinal_position
"""


def buscar(padrao: str, mostrar_colunas: bool = False) -> None:
    tabelas = query(SQL, (f"%{padrao}%",))
    print(f"\n{len(tabelas)} tabelas com '{padrao}':")
    for t in tabelas:
        print(f"  - {t['table_name']}")
        if mostrar_colunas:
            for c in query(SQL_COLS, (t["table_name"],)):
                print(f"      {c['column_name']:40s}  {c['data_type']}")


if __name__ == "__main__":
    padrao = sys.argv[1] if len(sys.argv) > 1 else ""
    cols = "--cols" in sys.argv
    buscar(padrao, cols)
