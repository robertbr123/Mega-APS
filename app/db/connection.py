"""Conexão read-only com o PostgreSQL do e-SUS APS."""
from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import Any, Iterator

import psycopg
from psycopg.rows import dict_row

from app.config import settings

log = logging.getLogger(__name__)


@contextmanager
def get_conn() -> Iterator[psycopg.Connection]:
    conn = psycopg.connect(settings.dsn, row_factory=dict_row)
    try:
        conn.execute("SET default_transaction_read_only = ON")
        conn.execute("SET statement_timeout = '120s'")
        yield conn
    finally:
        conn.close()


def query(sql: str, params: tuple | dict | None = None) -> list[dict[str, Any]]:
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(sql, params or ())
        return cur.fetchall()


def query_one(sql: str, params: tuple | dict | None = None) -> dict[str, Any] | None:
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(sql, params or ())
        return cur.fetchone()


def ping() -> dict[str, Any]:
    row = query_one("SELECT current_database() AS db, version() AS versao, current_user AS usuario")
    return row or {}


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        info = ping()
        print(f"OK  conectado em {info['db']}@{settings.db_host}:{settings.db_port}")
        print(f"    usuario: {info['usuario']}")
        print(f"    versao : {info['versao'][:80]}")
    except Exception as exc:
        print(f"ERRO na conexao: {exc}")
        raise SystemExit(1)
