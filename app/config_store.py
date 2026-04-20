"""Configurações dinâmicas (editáveis pelo admin via UI).

Armazena em SQLite (users.db) para evitar outra infra. Cada chave é 1 linha.
"""
from __future__ import annotations
import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "users.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS config (
    k TEXT PRIMARY KEY,
    v TEXT NOT NULL
);
"""


@contextmanager
def _c():
    con = sqlite3.connect(str(DB)); con.row_factory = sqlite3.Row
    try: yield con; con.commit()
    finally: con.close()


def init():
    with _c() as con: con.executescript(SCHEMA)


def get(key: str, default=None):
    with _c() as con:
        r = con.execute("SELECT v FROM config WHERE k=?", (key,)).fetchone()
        return json.loads(r["v"]) if r else default


def set_(key: str, value) -> None:
    with _c() as con:
        con.execute("INSERT INTO config (k, v) VALUES (?, ?) "
                    "ON CONFLICT(k) DO UPDATE SET v = excluded.v",
                    (key, json.dumps(value)))


def all_() -> dict:
    with _c() as con:
        return {r["k"]: json.loads(r["v"]) for r in con.execute("SELECT k, v FROM config")}


def override_indicator_meta(codigo: str, meta: float) -> None:
    set_(f"meta.{codigo.upper()}", float(meta))


def get_indicator_meta(codigo: str, default: float) -> float:
    return float(get(f"meta.{codigo.upper()}", default))
