"""Configuração de conexão com o banco. Lê as variáveis do arquivo .env (pasta analytics-python)."""
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.engine import URL

load_dotenv(Path(__file__).resolve().parent / ".env")


def database_url() -> URL:
    """Monta o endereço do banco com as variáveis DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD e DB_SSLMODE.

    No Azure Database for PostgreSQL use DB_SSLMODE=require.
    """
    return URL.create(
        "postgresql+psycopg",
        username=os.getenv("DB_USER", "cti"),
        password=os.getenv("DB_PASSWORD", "cti123"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "ctiinsights"),
        query={"sslmode": os.getenv("DB_SSLMODE", "prefer")},
    )