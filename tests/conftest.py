"""Fixtures compartidos: base de pruebas `app_test` (nunca la base `app`; `require_a_test_database` lo hace cumplir)."""
from __future__ import annotations

import os

import psycopg
import pytest
import pytest_asyncio
from psycopg.conninfo import make_conninfo

from app.store import Store

TEST_DSN = os.environ.get("TEST_DATABASE_URL", "postgresql://app:app@localhost:5432/app_test")
_HINT = "docker compose up -d db"


def require_a_test_database(dsn: str) -> None:
    """Detiene la corrida si la base de `dsn` no tiene `test` entre las partes de su nombre separadas por `_`
    (app_test y app_test_<etiqueta> pasan; `app` no). La fixture `store` tira el esquema de esa base: apuntada a `app`
    por error, borraría el estudio y la demo pagados. pytest.exit y no skip, que escondería el error; el mensaje da
    el nombre de la base, nunca el DSN con su contraseña."""
    name = psycopg.conninfo.conninfo_to_dict(dsn).get("dbname") or ""
    if "test" not in name.split("_"):
        named = repr(name) if name else "no database"
        pytest.exit(f"TEST_DATABASE_URL names {named}, but the database tests drop the schema of the database they "
                    "use: point it at a test database such as app_test or app_test_<label>.", returncode=2)


async def _ensure_database(dsn: str) -> None:
    """Crea la base de pruebas si no existe (conectándose a `postgres`)."""
    name = psycopg.conninfo.conninfo_to_dict(dsn).get("dbname")
    admin = make_conninfo(dsn, dbname="postgres")
    async with await psycopg.AsyncConnection.connect(admin, autocommit=True, connect_timeout=3) as conn:
        cur = await conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (name,))
        if await cur.fetchone() is None:
            await conn.execute(psycopg.sql.SQL("CREATE DATABASE {}").format(psycopg.sql.Identifier(name)))


@pytest_asyncio.fixture
async def store():
    require_a_test_database(TEST_DSN)  # antes de crear la base o de conectarse
    try:
        await _ensure_database(TEST_DSN)
        s = await Store.open(TEST_DSN)
    except psycopg.OperationalError:
        pytest.skip(_HINT)
    try:
        # Conexión aparte: el pool del Store puede no estar libre para tirar el esquema.
        async with await psycopg.AsyncConnection.connect(TEST_DSN, autocommit=True) as conn:
            await conn.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public")
        await s.apply_schema()
        yield s
    finally:
        await s.close()


@pytest_asyncio.fixture
async def exp(store):
    eid, _ = await store.create_experiment(
        query="best crm?", brand="monday", brand_aliases=["monday.com"], competitors=["HubSpot"],
        sources=["g2.com"], engine_mode="replay", model="m", tool_version="t", est_cost_usd=1.0,
    )
    return eid
