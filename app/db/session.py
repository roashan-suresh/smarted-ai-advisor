from collections.abc import Generator

from psycopg_pool import ConnectionPool
from psycopg.rows import dict_row

from app.config import settings

# Pool is initialised once when this module is first imported.
# min_size=2  — always keep 2 connections warm
# max_size=10 — never exceed 10 simultaneous connections (safe for Railway free tier)
# timeout=30  — if all 10 are busy, wait up to 30s before raising an error

pool: ConnectionPool | None = None


def build_conninfo() -> str:
    return (
        f"host={settings.db_host} "
        f"port={settings.db_port} "
        f"dbname={settings.db_name} "
        f"user={settings.db_user} "
        f"password={settings.db_password}"
    )


def get_pool() -> ConnectionPool:
    global pool
    if pool is None:
        pool = ConnectionPool(
            conninfo=build_conninfo(),
            min_size=2,
            max_size=10,
            timeout=30,
            kwargs={"row_factory": dict_row},
        )
    return pool


def close_pool() -> None:
    global pool
    if pool is not None:
        pool.close()
        pool = None


def get_connection() -> Generator:
    """
    FastAPI dependency — borrows a connection from the pool per request
    and returns it automatically when the request is done.
    """
    with get_pool().connection() as conn:
        yield conn
