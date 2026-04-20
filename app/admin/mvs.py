"""Gestão das views materializadas no schema mega_aps."""
from __future__ import annotations
from pathlib import Path
from datetime import datetime

from app.db.connection import query, get_conn

SQL_PATH = Path(__file__).resolve().parents[2] / "sql" / "mv" / "create_mvs.sql"

MV_NAMES = ["mv_gestantes", "mv_risco_cardio", "mv_criancas", "mv_ultima_fai"]


def existe() -> bool:
    r = query("SELECT 1 FROM information_schema.schemata WHERE schema_name = 'mega_aps'")
    return bool(r)


def criar() -> dict:
    """Cria o schema e as MVs. Idempotente — dá CREATE IF NOT EXISTS / DROP IF EXISTS."""
    sql = SQL_PATH.read_text(encoding="utf-8")
    # psycopg3 não roda múltiplos statements num execute com DDL facilmente;
    # dividimos em blocos por ';' top-level
    with get_conn() as conn:
        conn.execute("SET default_transaction_read_only = OFF")
        with conn.cursor() as cur:
            cur.execute(sql)
        conn.commit()
    return status()


def refresh(concurrent: bool = False) -> dict:
    """Atualiza os dados das MVs. CONCURRENTLY requer índice único — não usar por padrão."""
    cmd = "REFRESH MATERIALIZED VIEW" + (" CONCURRENTLY" if concurrent else "") + " mega_aps.{}"
    started = datetime.utcnow()
    resultados = []
    with get_conn() as conn:
        conn.execute("SET default_transaction_read_only = OFF")
        for mv in MV_NAMES:
            t0 = datetime.utcnow()
            try:
                with conn.cursor() as cur:
                    cur.execute(cmd.format(mv))
                conn.commit()
                resultados.append({"mv": mv, "ok": True, "ms": int((datetime.utcnow() - t0).total_seconds() * 1000)})
            except Exception as e:
                conn.rollback()
                resultados.append({"mv": mv, "ok": False, "erro": str(e)})
    return {
        "iniciado": started.isoformat(),
        "concluido": datetime.utcnow().isoformat(),
        "total_ms": int((datetime.utcnow() - started).total_seconds() * 1000),
        "resultados": resultados,
    }


def status() -> dict:
    if not existe():
        return {"schema": "mega_aps", "existe": False, "views": []}
    rows = query("""
        SELECT c.relname AS nome,
               pg_size_pretty(pg_total_relation_size(c.oid)) AS tamanho,
               (SELECT reltuples::bigint FROM pg_class WHERE oid = c.oid) AS linhas_aprox
        FROM pg_class c
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'mega_aps' AND c.relkind = 'm'
        ORDER BY c.relname
    """)
    return {"schema": "mega_aps", "existe": True, "views": rows}
