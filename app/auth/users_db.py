"""Banco de usuários local (SQLite) — separado do e-SUS.

Roles:
  admin      — tudo
  gestor     — lê tudo, exporta, sem editar usuários
  medico     — clínico completo (pacientes, indicadores, BPA)
  enfermeiro — clínico completo
  odonto     — saúde bucal + pacientes
  tecnico    — leitura + busca ativa
  acs        — só seu território (microárea)
"""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime
from typing import Any

DB_PATH = Path(__file__).resolve().parents[2] / "users.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    email TEXT,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('admin','gestor','medico','enfermeiro','odonto','tecnico','acs')),
    cbo TEXT,                       -- opcional
    cns TEXT,                       -- opcional
    equipe_ine TEXT,                -- vinculação de equipe (INE)
    cnes TEXT,                      -- vinculação de UBS (CNES)
    microarea TEXT,                 -- para ACS
    ativo INTEGER NOT NULL DEFAULT 1,
    criado_em TEXT NOT NULL,
    ultimo_login TEXT
);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);

CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL,
    username TEXT,
    role TEXT,
    acao TEXT NOT NULL,        -- login, logout, login_falho, create_user, update_user, ...
    detalhe TEXT
);
CREATE INDEX IF NOT EXISTS idx_audit_ts ON audit_log(ts);

-- Overrides da matriz de permissões. Registro presente = override em relação
-- ao default definido em app/auth/permissions.py. enabled=1 concede, 0 revoga.
CREATE TABLE IF NOT EXISTS role_permissions (
    role TEXT NOT NULL,
    codigo TEXT NOT NULL,
    enabled INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (role, codigo)
);
"""


@contextmanager
def _conn():
    con = sqlite3.connect(str(DB_PATH))
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    finally:
        con.close()


def init_db() -> None:
    with _conn() as con:
        con.executescript(SCHEMA)
        # Migração idempotente: adiciona colunas novas se faltarem
        cols = {r["name"] for r in con.execute("PRAGMA table_info(users)").fetchall()}
        if "cnes" not in cols:
            con.execute("ALTER TABLE users ADD COLUMN cnes TEXT")
        if "onboarded" not in cols:
            con.execute("ALTER TABLE users ADD COLUMN onboarded INTEGER NOT NULL DEFAULT 0")
            # Usuários antigos (que já usavam o sistema) são marcados como onboarded
            con.execute("UPDATE users SET onboarded = 1 WHERE ultimo_login IS NOT NULL")


def create_user(
    username: str, full_name: str, password_hash: str, role: str,
    email: str | None = None, cbo: str | None = None, cns: str | None = None,
    equipe_ine: str | None = None, cnes: str | None = None, microarea: str | None = None,
) -> int:
    with _conn() as con:
        cur = con.execute(
            """INSERT INTO users (username, full_name, email, password_hash, role,
                                   cbo, cns, equipe_ine, cnes, microarea, criado_em)
               VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (username, full_name, email, password_hash, role, cbo, cns,
             equipe_ine, cnes, microarea, datetime.utcnow().isoformat()),
        )
        return cur.lastrowid


def get_user(username: str) -> dict[str, Any] | None:
    with _conn() as con:
        r = con.execute("SELECT * FROM users WHERE username = ? AND ativo = 1", (username,)).fetchone()
        return dict(r) if r else None


def get_user_by_id(uid: int) -> dict[str, Any] | None:
    with _conn() as con:
        r = con.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
        return dict(r) if r else None


def count_users() -> int:
    with _conn() as con:
        return con.execute("SELECT COUNT(*) FROM users").fetchone()[0]


def list_users() -> list[dict]:
    with _conn() as con:
        return [dict(r) for r in con.execute(
            "SELECT id, username, full_name, email, role, cbo, equipe_ine, cnes, microarea, ativo, criado_em, ultimo_login FROM users ORDER BY username"
        ).fetchall()]


def update_user(uid: int, **fields) -> None:
    permitidos = {"full_name", "email", "role", "cbo", "cns", "equipe_ine", "cnes", "microarea", "ativo", "password_hash", "onboarded"}
    fields = {k: v for k, v in fields.items() if k in permitidos}
    if not fields:
        return
    sets = ", ".join(f"{k} = ?" for k in fields)
    vals = list(fields.values()) + [uid]
    with _conn() as con:
        con.execute(f"UPDATE users SET {sets} WHERE id = ?", vals)


def touch_login(username: str) -> None:
    with _conn() as con:
        con.execute("UPDATE users SET ultimo_login = ? WHERE username = ?",
                    (datetime.utcnow().isoformat(), username))


def audit(username: str | None, role: str | None, acao: str, detalhe: str = "") -> None:
    with _conn() as con:
        con.execute("INSERT INTO audit_log (ts, username, role, acao, detalhe) VALUES (?,?,?,?,?)",
                    (datetime.utcnow().isoformat(), username, role, acao, detalhe))


def audit_log(limite: int = 200) -> list[dict]:
    with _conn() as con:
        return [dict(r) for r in con.execute(
            "SELECT * FROM audit_log ORDER BY ts DESC LIMIT ?", (limite,)
        ).fetchall()]


def has_users() -> bool:
    with _conn() as con:
        return con.execute("SELECT COUNT(*) AS n FROM users").fetchone()[0] > 0


def count_by_role() -> dict[str, int]:
    with _conn() as con:
        rows = con.execute(
            "SELECT role, COUNT(*) AS n FROM users WHERE ativo = 1 GROUP BY role"
        ).fetchall()
        return {r["role"]: r["n"] for r in rows}


def delete_user(uid: int) -> None:
    with _conn() as con:
        con.execute("DELETE FROM users WHERE id = ?", (uid,))


# --- Overrides de permissões por role ---

def get_role_overrides() -> dict[tuple[str, str], int]:
    """Retorna {(role, codigo): enabled} para todos os overrides salvos."""
    with _conn() as con:
        rows = con.execute("SELECT role, codigo, enabled FROM role_permissions").fetchall()
        return {(r["role"], r["codigo"]): r["enabled"] for r in rows}


def set_role_permissions(role: str, codigos_enabled: dict[str, bool]) -> None:
    """Define overrides para um role. codigos_enabled: {'pacientes.buscar': True, ...}.
    Persiste como override (sempre grava), para permitir auditoria e que
    mudanças no default do código não reimpactem roles já customizados."""
    with _conn() as con:
        for codigo, enabled in codigos_enabled.items():
            con.execute(
                """INSERT INTO role_permissions (role, codigo, enabled)
                   VALUES (?,?,?)
                   ON CONFLICT(role, codigo) DO UPDATE SET enabled = excluded.enabled""",
                (role, codigo, 1 if enabled else 0),
            )


def reset_role_permissions(role: str) -> None:
    """Remove todos os overrides do role — volta ao default definido no código."""
    with _conn() as con:
        con.execute("DELETE FROM role_permissions WHERE role = ?", (role,))
