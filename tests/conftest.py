"""Fixtures compartidos: base de pruebas `app_test` (nunca la base `app`; `require_a_test_database` lo hace cumplir) y
pruebas aisladas del .env y del entorno del desarrollador (R92)."""
from __future__ import annotations

import os

import psycopg
import pytest
import pytest_asyncio
from psycopg.conninfo import make_conninfo

from app.config import Settings, get_settings
from app.store import Store

TEST_DSN = os.environ.get("TEST_DATABASE_URL", "postgresql://app:app@localhost:5432/app_test")
_HINT = "docker compose up -d db"
# Lo que ninguna página ni el README dicen (A8): una sola lista para todas las pruebas. El segundo nombre se arma por
# partes para que no quede escrito en el repo.
FORBIDDEN = ("quitafuentes", "jen" + "ga", "get recommended", "perplexity")
# Las variables que Settings leería del entorno: una por campo, sin distinguir mayúsculas, como pydantic-settings.
_SETTINGS_VARS = {name.upper() for name in Settings.model_fields}


@pytest.fixture(autouse=True)
def _without_the_developers_settings(monkeypatch):
    """R92: ninguna prueba lee el .env del desarrollador ni su entorno para los campos de Settings. Settings lee .env
    desde el directorio de trabajo, y para el estudio ese .env lleva ENGINE_MODE=live y la llave de la API.

    Cada prueba arranca sin esas variables, sin .env y sin el Settings que get_settings() guardó antes (app.worker lo
    llama al importarse); la que necesita un valor lo pasa explícito. Así, Settings() y get_settings() dan siempre los
    valores por omisión: replay y sin llave."""
    for name in list(os.environ):
        if name.upper() in _SETTINGS_VARS:
            monkeypatch.delenv(name)
    monkeypatch.setitem(Settings.model_config, "env_file", None)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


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
