"""Camada PostgreSQL para licenças, log de checks e chaves RSA."""
from __future__ import annotations
import json
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS licencas (
    id SERIAL PRIMARY KEY,
    ibge TEXT NOT NULL UNIQUE,
    cidade TEXT NOT NULL,
    uf TEXT,
    cliente_nome TEXT NOT NULL,
    email_contato TEXT,
    telefone TEXT,
    status TEXT NOT NULL DEFAULT 'ativa',
    trial BOOLEAN NOT NULL DEFAULT FALSE,
    expira_em DATE NOT NULL,
    modulos JSONB NOT NULL DEFAULT '[]'::jsonb,
    install_uuid TEXT,
    versao_cliente TEXT,
    ultimo_check TIMESTAMPTZ,
    total_checks INTEGER NOT NULL DEFAULT 0,
    observacoes TEXT,
    nome_secretario TEXT,
    responsavel_instalacao TEXT,
    criada_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    atualizada_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lic_ibge ON licencas(ibge);
CREATE INDEX IF NOT EXISTS idx_lic_status ON licencas(status);

CREATE TABLE IF NOT EXISTS check_log (
    id BIGSERIAL PRIMARY KEY,
    ibge TEXT NOT NULL,
    ts TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    install_uuid TEXT,
    versao TEXT,
    ip TEXT,
    resultado TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_check_ibge_ts ON check_log(ibge, ts);

-- Migrações seguras (adiciona colunas se nao existirem)
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='licencas' AND column_name='nome_secretario') THEN
    ALTER TABLE licencas ADD COLUMN nome_secretario TEXT;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='licencas' AND column_name='responsavel_instalacao') THEN
    ALTER TABLE licencas ADD COLUMN responsavel_instalacao TEXT;
  END IF;
END $$;

-- Armazena as chaves RSA (1 linha sempre). Backup do Postgres cobre tudo.
CREATE TABLE IF NOT EXISTS chaves_rsa (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    private_pem TEXT NOT NULL,
    public_pem TEXT NOT NULL,
    criada_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Configurações globais do sistema administrador (email, whatsapp, logo, etc.)
CREATE TABLE IF NOT EXISTS sistema_config (
    chave TEXT PRIMARY KEY,
    valor TEXT NOT NULL
);
"""


_pool: ConnectionPool | None = None


def init_db() -> None:
    """Cria pool e tabelas. Chamado no startup."""
    global _pool
    _pool = ConnectionPool(conninfo=config.DATABASE_URL, min_size=1, max_size=10,
                           kwargs={"row_factory": dict_row})
    _pool.wait()
    with _pool.connection() as con:
        con.execute(SCHEMA)


@contextmanager
def _conn():
    if _pool is None:
        raise RuntimeError("Pool não inicializado (init_db ainda não chamado)")
    with _pool.connection() as con:
        yield con


# --- CRUD de licenças ---

def list_licencas(
    status: str | None = None,
    busca: str | None = None,
    trial: bool | None = None,
) -> list[dict]:
    sql = "SELECT * FROM licencas WHERE 1=1"
    params: list = []
    if status:
        sql += " AND status = %s"
        params.append(status)
    if trial is not None:
        sql += " AND trial = %s"
        params.append(trial)
    if busca:
        sql += " AND (ibge ILIKE %s OR cidade ILIKE %s OR cliente_nome ILIKE %s)"
        t = f"%{busca}%"
        params += [t, t, t]
    sql += " ORDER BY atualizada_em DESC"
    with _conn() as con:
        rows = con.execute(sql, params).fetchall()
    return [_normalizar(r) for r in rows]


def get_by_ibge(ibge: str) -> dict | None:
    with _conn() as con:
        r = con.execute("SELECT * FROM licencas WHERE ibge = %s", (ibge,)).fetchone()
    return _normalizar(r) if r else None


def get_by_install_uuid(install_uuid: str) -> dict | None:
    """Busca a licença mais recente associada a um install_uuid."""
    with _conn() as con:
        r = con.execute(
            "SELECT * FROM licencas WHERE install_uuid = %s ORDER BY criada_em DESC LIMIT 1",
            (install_uuid,),
        ).fetchone()
    return _normalizar(r) if r else None


def migrar_trial_para_ibge(lic_id: int, ibge: str, cidade: str, uf: str | None) -> dict | None:
    """Atualiza o IBGE/cidade de um trial criado antes do primeiro acesso."""
    with _conn() as con:
        r = con.execute(
            """UPDATE licencas SET ibge = %s, cidade = %s, uf = %s, atualizada_em = NOW()
               WHERE id = %s AND ibge != %s RETURNING *""",
            (ibge, cidade, uf, lic_id, ibge),
        ).fetchone()
    return _normalizar(r) if r else None


def get_by_id(lid: int) -> dict | None:
    with _conn() as con:
        r = con.execute("SELECT * FROM licencas WHERE id = %s", (lid,)).fetchone()
    return _normalizar(r) if r else None


def create_licenca(data: dict) -> dict:
    modulos = json.dumps(data.get("modulos") or [])
    with _conn() as con:
        r = con.execute(
            """INSERT INTO licencas
               (ibge, cidade, uf, cliente_nome, email_contato, telefone, status, trial,
                expira_em, modulos, install_uuid, observacoes,
                nome_secretario, responsavel_instalacao)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s,%s,%s,%s)
               RETURNING *""",
            (
                data["ibge"], data["cidade"], data.get("uf"), data["cliente_nome"],
                data.get("email_contato"), data.get("telefone"),
                data.get("status", "ativa"),
                bool(data.get("trial")),
                data["expira_em"],
                modulos,
                data.get("install_uuid"),
                data.get("observacoes"),
                data.get("nome_secretario"),
                data.get("responsavel_instalacao"),
            ),
        ).fetchone()
    return _normalizar(r)


def update_licenca(lid: int, **fields) -> dict | None:
    permitidos = {
        "cidade", "uf", "cliente_nome", "email_contato", "telefone",
        "status", "trial", "expira_em", "modulos", "observacoes",
        "install_uuid", "versao_cliente", "ultimo_check",
        "nome_secretario", "responsavel_instalacao",
    }
    fields = {k: v for k, v in fields.items() if k in permitidos and v is not None}
    if not fields:
        return get_by_id(lid)
    if "modulos" in fields and not isinstance(fields["modulos"], str):
        fields["modulos"] = json.dumps(fields["modulos"])
    sets_sql = []
    vals = []
    for k, v in fields.items():
        if k == "modulos":
            sets_sql.append(f"{k} = %s::jsonb")
        else:
            sets_sql.append(f"{k} = %s")
        vals.append(v)
    sets_sql.append("atualizada_em = NOW()")
    vals.append(lid)
    sql = f"UPDATE licencas SET {', '.join(sets_sql)} WHERE id = %s RETURNING *"
    with _conn() as con:
        r = con.execute(sql, vals).fetchone()
    return _normalizar(r) if r else None


def delete_licenca(lid: int) -> None:
    with _conn() as con:
        con.execute("DELETE FROM licencas WHERE id = %s", (lid,))


def incrementar_check(ibge: str, install_uuid: str | None, versao: str | None) -> None:
    with _conn() as con:
        con.execute(
            """UPDATE licencas
               SET total_checks = total_checks + 1,
                   ultimo_check = NOW(),
                   install_uuid = COALESCE(%s, install_uuid),
                   versao_cliente = COALESCE(%s, versao_cliente),
                   atualizada_em = NOW()
               WHERE ibge = %s""",
            (install_uuid, versao, ibge),
        )


def registrar_check(ibge: str, install_uuid: str | None, versao: str | None,
                    ip: str | None, resultado: str) -> None:
    with _conn() as con:
        con.execute(
            "INSERT INTO check_log (ibge, install_uuid, versao, ip, resultado) VALUES (%s,%s,%s,%s,%s)",
            (ibge, install_uuid, versao, ip, resultado),
        )


def metricas() -> dict:
    today = datetime.now(timezone.utc).date()
    em30dias = today + timedelta(days=30)
    with _conn() as con:
        total = con.execute("SELECT COUNT(*) AS n FROM licencas").fetchone()["n"]
        ativas = con.execute(
            "SELECT COUNT(*) AS n FROM licencas WHERE status='ativa' AND expira_em >= %s",
            (today,),
        ).fetchone()["n"]
        expiradas = con.execute(
            "SELECT COUNT(*) AS n FROM licencas WHERE expira_em < %s",
            (today,),
        ).fetchone()["n"]
        trial = con.execute(
            "SELECT COUNT(*) AS n FROM licencas WHERE trial=TRUE AND status='ativa' AND expira_em >= %s",
            (today,),
        ).fetchone()["n"]
        expirando = con.execute(
            "SELECT COUNT(*) AS n FROM licencas WHERE status='ativa' AND expira_em BETWEEN %s AND %s",
            (today, em30dias),
        ).fetchone()["n"]
        checks_24h = con.execute(
            "SELECT COUNT(*) AS n FROM check_log WHERE ts >= NOW() - INTERVAL '1 day'"
        ).fetchone()["n"]
        novos_7dias = con.execute(
            "SELECT COUNT(*) AS n FROM licencas WHERE criada_em >= NOW() - INTERVAL '7 days'"
        ).fetchone()["n"]
    return {
        "total": total, "ativas": ativas, "expiradas": expiradas,
        "trial": trial, "expirando_em_30_dias": expirando,
        "checks_24h": checks_24h, "novos_7dias": novos_7dias,
    }


# --- Chaves RSA persistentes ---

def get_chaves_rsa() -> tuple[str, str] | None:
    with _conn() as con:
        r = con.execute("SELECT private_pem, public_pem FROM chaves_rsa WHERE id = 1").fetchone()
    return (r["private_pem"], r["public_pem"]) if r else None


def salvar_chaves_rsa(private_pem: str, public_pem: str) -> None:
    with _conn() as con:
        con.execute(
            """INSERT INTO chaves_rsa (id, private_pem, public_pem) VALUES (1, %s, %s)
               ON CONFLICT (id) DO UPDATE SET private_pem = EXCLUDED.private_pem,
                                              public_pem = EXCLUDED.public_pem""",
            (private_pem, public_pem),
        )


# --- Trial automático ---

def criar_trial(ibge: str, cidade: str, uf: str | None, install_uuid: str | None) -> dict:
    expira = (datetime.now(timezone.utc) + timedelta(days=config.TRIAL_DIAS)).date()
    return create_licenca({
        "ibge": ibge,
        "cidade": cidade or f"Município {ibge}",
        "uf": uf,
        "cliente_nome": f"Trial — {cidade or ibge}",
        "status": "aguardando_aprovacao",  # Aprovação manual obrigatória
        "trial": True,
        "expira_em": expira.isoformat(),
        "modulos": ["isf", "qualidade", "bpa"],
        "install_uuid": install_uuid,
        "observacoes": f"Trial de {config.TRIAL_DIAS} dias. Aguardando aprovação manual.",
    })


def aprovar_trial(lid: int) -> dict | None:
    """Aprova um trial em aguardando_aprovacao, ativando-o para uso imediato."""
    return update_licenca(lid, status="ativa")


# --- Helpers ---

def _normalizar(row: dict | None) -> dict:
    """Converte tipos Postgres → JSON-friendly."""
    if not row:
        return {}
    d = dict(row)
    # datas → ISO string
    for k in ("expira_em", "criada_em", "atualizada_em", "ultimo_check"):
        if k in d and d[k] is not None and not isinstance(d[k], str):
            d[k] = d[k].isoformat() if hasattr(d[k], "isoformat") else str(d[k])
    # jsonb vem como list/dict — mantém
    if "modulos" in d and isinstance(d["modulos"], str):
        try: d["modulos"] = json.loads(d["modulos"])
        except Exception: d["modulos"] = []
    return d


# --- Configurações do sistema ---

_CONFIG_DEFAULTS = {
    "email_contato": "",
    "whatsapp": "",
    "logo_url": "",
    "nome_sistema": "Mega APS",
    "mensagem_trial_esgotado": (
        "O período de avaliação gratuita para este município já foi utilizado. "
        "Para contratar o Mega APS, entre em contato conosco."
    ),
    # Atualização: vers\u00e3o mais recente dispon\u00edvel e URL de download (GitHub Releases)
    "versao_disponivel": "",   # ex: "1.1.0" — vazio = sem atualiza\u00e7\u00e3o disponível
    "url_download": "",        # ex: "https://github.com/.../releases/download/v1.1.0/mega-aps.zip"
}


def get_config() -> dict:
    with _conn() as con:
        rows = con.execute("SELECT chave, valor FROM sistema_config").fetchall()
    dados = dict(_CONFIG_DEFAULTS)
    dados.update({r["chave"]: r["valor"] for r in rows})
    return dados


def set_config(campos: dict) -> dict:
    permitidas = set(_CONFIG_DEFAULTS.keys())
    with _conn() as con:
        for k, v in campos.items():
            if k in permitidas:
                con.execute(
                    "INSERT INTO sistema_config (chave, valor) VALUES (%s, %s) "
                    "ON CONFLICT (chave) DO UPDATE SET valor = EXCLUDED.valor",
                    (k, str(v)),
                )
    return get_config()
