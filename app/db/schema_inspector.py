"""Inspeciona o schema do e-SUS APS e grava docs/schema.md."""
from __future__ import annotations

from pathlib import Path

from app.db.connection import query

SQL_TABELAS = """
SELECT
    t.table_name AS tabela,
    (SELECT reltuples::bigint FROM pg_class WHERE relname = t.table_name) AS linhas_aprox
FROM information_schema.tables t
WHERE t.table_schema = 'public'
  AND t.table_type = 'BASE TABLE'
  AND (
        t.table_name LIKE 'tb_cidadao%%' OR t.table_name LIKE 'tb_cds_%%'
     OR t.table_name LIKE 'tb_prontuario%%' OR t.table_name LIKE 'tb_atend%%'
     OR t.table_name LIKE 'tb_unidade%%' OR t.table_name LIKE 'tb_equipe%%'
     OR t.table_name LIKE 'tb_prof%%' OR t.table_name LIKE 'tb_ciap%%'
     OR t.table_name LIKE 'tb_cid%%' OR t.table_name LIKE 'tb_proced%%'
     OR t.table_name LIKE 'tb_pre_natal%%' OR t.table_name LIKE 'tb_consulta%%'
     OR t.table_name LIKE 'tl_cds_%%'
  )
ORDER BY t.table_name
"""

SQL_COLUNAS = """
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema = 'public' AND table_name = %s
ORDER BY ordinal_position
"""


def gerar_relatorio(saida: Path) -> None:
    tabelas = query(SQL_TABELAS)
    linhas: list[str] = ["# Schema e-SUS APS (descoberto automaticamente)", ""]
    linhas.append(f"Total de tabelas relevantes: **{len(tabelas)}**\n")
    for t in tabelas:
        nome = t["tabela"]
        linhas_aprox = t.get("linhas_aprox") or 0
        linhas.append(f"## `{nome}`  (~{linhas_aprox:,} linhas)")
        colunas = query(SQL_COLUNAS, (nome,))
        if not colunas:
            linhas.append("_sem colunas detectadas_\n")
            continue
        linhas.append("| coluna | tipo | null |")
        linhas.append("|---|---|---|")
        for c in colunas:
            linhas.append(f"| `{c['column_name']}` | {c['data_type']} | {c['is_nullable']} |")
        linhas.append("")
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text("\n".join(linhas), encoding="utf-8")
    print(f"OK  {len(tabelas)} tabelas -> {saida}")


if __name__ == "__main__":
    destino = Path(__file__).resolve().parents[2] / "docs" / "schema.md"
    gerar_relatorio(destino)
