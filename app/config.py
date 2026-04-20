from dataclasses import dataclass
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


@dataclass(frozen=True)
class Settings:
    db_host: str = os.getenv("ESUS_DB_HOST", "localhost")
    db_port: int = int(os.getenv("ESUS_DB_PORT", "5433"))
    db_name: str = os.getenv("ESUS_DB_NAME", "esus")
    db_user: str = os.getenv("ESUS_DB_USER", "postgres")
    db_password: str = os.getenv("ESUS_DB_PASSWORD", "")

    municipio_ibge: str = os.getenv("MUNICIPIO_IBGE", "")
    municipio_nome: str = os.getenv("MUNICIPIO_NOME", "")
    populacao: int = int(os.getenv("POPULACAO", "0"))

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
