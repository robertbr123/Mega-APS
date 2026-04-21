from dataclasses import dataclass, field
from pathlib import Path
import os
import re
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# ---------------------------------------------------------------------------
# Leitura automática das credenciais do e-SUS
# Arquivo padrão: C:\Program Files\e-SUS\webserver\config\credenciais.txt
# Formato esperado (uma por linha):  chave=valor
#   Exemplo:  usuario=postgres
#             senha=abc123
# ---------------------------------------------------------------------------
_CREDENCIAIS_PATH = Path(
    os.getenv(
        "ESUS_CREDENCIAIS_PATH",
        r"C:\Program Files\e-SUS\webserver\config\credenciais.txt",
    )
)

def _ler_credenciais() -> dict[str, str]:
    """Lê usuario/senha do arquivo de credenciais do e-SUS.

    Formato esperado no arquivo:
        Usuário com acesso completo
        usuário: postgres
        senha: minhasenha

    Pega sempre o PRIMEIRO par usuário/senha encontrado (acesso completo).
    Suporta tanto 'usuario' quanto 'usuário' (com acento).
    """
    creds: dict[str, str] = {}
    try:
        for linha in _CREDENCIAIS_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
            linha = linha.strip()
            if ":" not in linha or linha.startswith("#"):
                continue
            chave, _, valor = linha.partition(":")
            chave_norm = chave.strip().lower().replace("á", "a").replace("é", "e")
            valor = valor.strip()
            # Pega só o primeiro usuario/senha encontrado (acesso completo)
            if chave_norm in ("usuario", "user") and "usuario" not in creds:
                creds["usuario"] = valor
            elif chave_norm == "senha" and "senha" not in creds:
                creds["senha"] = valor
            # Para quando já tem os dois
            if "usuario" in creds and "senha" in creds:
                break
    except Exception:
        pass
    return creds

_creds = _ler_credenciais()

# Credenciais: .env tem prioridade; fallback para credenciais.txt; fallback para padrão
_DB_USER = os.getenv("ESUS_DB_USER") or _creds.get("usuario") or "postgres"
_DB_PASS = os.getenv("ESUS_DB_PASSWORD") or _creds.get("senha") or ""
_DB_HOST = os.getenv("ESUS_DB_HOST", "localhost")
_DB_PORT = int(os.getenv("ESUS_DB_PORT", "5433"))
_DB_NAME = os.getenv("ESUS_DB_NAME", "esus")


# ---------------------------------------------------------------------------
# Descoberta automática do município no banco e-SUS
# ---------------------------------------------------------------------------
def _descobrir_municipio() -> tuple[str, str, int]:
    """Busca co_municipio_ibge e no_municipio no banco e-SUS.
    Retorna (ibge, nome, populacao). Usa .env como prioridade."""
    ibge_env = os.getenv("MUNICIPIO_IBGE", "")
    nome_env = os.getenv("MUNICIPIO_NOME", "")
    pop_env  = int(os.getenv("POPULACAO", "0"))

    # Se .env já tem os dados, usa direto
    if ibge_env and nome_env:
        return ibge_env, nome_env, pop_env

    try:
        import psycopg
        dsn = (
            f"host={_DB_HOST} port={_DB_PORT} dbname={_DB_NAME} "
            f"user={_DB_USER} password={_DB_PASS} "
            f"connect_timeout=5"
        )
        with psycopg.connect(dsn) as conn:
            # Tenta tabela tb_municipio (estrutura padrão do e-SUS PEC)
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT co_municipio_ibge, no_municipio,
                           COALESCE(nu_populacao, 0) AS nu_populacao
                    FROM tb_municipio
                    WHERE st_ativo = true
                    ORDER BY co_municipio_ibge
                    LIMIT 1
                """)
                row = cur.fetchone()
                if row:
                    ibge = str(row[0]).strip()
                    nome = str(row[1]).strip()
                    pop  = int(row[2]) if row[2] else pop_env
                    return ibge or ibge_env, nome or nome_env, pop
    except Exception:
        pass

    return ibge_env, nome_env, pop_env


_municipio_ibge, _municipio_nome, _populacao = _descobrir_municipio()


@dataclass(frozen=True)
class Settings:
    db_host: str = _DB_HOST
    db_port: int = _DB_PORT
    db_name: str = _DB_NAME
    db_user: str = _DB_USER
    db_password: str = _DB_PASS

    municipio_ibge: str = _municipio_ibge
    municipio_nome: str = _municipio_nome
    populacao: int = _populacao

    app_host: str = os.getenv("APP_HOST", "127.0.0.1")
    app_port: int = int(os.getenv("APP_PORT", "8080"))

    @property
    def dsn(self) -> str:
        return (
            f"host={self.db_host} port={self.db_port} "
            f"dbname={self.db_name} user={self.db_user} "
            f"password={self.db_password}"
        )


settings = Settings()
