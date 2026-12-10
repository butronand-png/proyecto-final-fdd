"""Lo compartido en tests/conftest.py: la guarda de la base de pruebas (O1) y la lista de palabras prohibidas (A8).

La fixture `store` tira el esquema `public` de la base que nombra TEST_DATABASE_URL antes de cada prueba. Solo acepta
una base cuyo nombre tenga `test` entre sus partes separadas por `_` (app_test, app_test_<etiqueta>), nunca `app`, y
detiene la corrida con pytest.exit, no con un skip que escondería el error.
"""
import re
from pathlib import Path

import psycopg
import pytest

import tests.conftest as conftest
from app.store import Store

STOP = ("TEST_DATABASE_URL names {}, but the database tests drop the schema of the database they use: point it at a "
        "test database such as app_test or app_test_<label>.")


@pytest.mark.parametrize("dsn", [
    "postgresql://app:app@localhost:5432/app_test",
    "postgresql://app:app@localhost:5432/app_test_fix_g3",
    "postgresql://app:app@localhost:5432/test",
    "dbname=app_test host=localhost user=app",
])
def test_the_guard_accepts_a_test_database(dsn):
    conftest.require_a_test_database(dsn)  # no detiene nada


@pytest.mark.parametrize(("dsn", "named"), [
    ("postgresql://app:app@localhost:5432/app", "'app'"),
    ("dbname=app host=localhost user=app", "'app'"),
    ("postgresql://app:app@localhost:5432/app_test?dbname=app", "'app'"),  # el parámetro gana sobre la ruta
    ("postgresql://app:app@localhost:5432/apptest", "'apptest'"),
    ("postgresql://app:app@localhost:5432/app_tests", "'app_tests'"),
    ("postgresql://app:app@localhost:5432/contest", "'contest'"),
    ("postgresql://app:app@localhost:5432", "no database"),  # libpq usaría el nombre del usuario: `app`
])
def test_the_guard_stops_the_run_for_any_other_database(dsn, named):
    with pytest.raises(pytest.exit.Exception) as stop:
        conftest.require_a_test_database(dsn)
    assert stop.value.returncode == 2
    assert stop.value.msg == STOP.format(named)
    assert "app:app" not in stop.value.msg  # el mensaje no repite la contraseña


def test_the_store_fixture_stops_before_it_creates_or_opens_anything(monkeypatch, request):
    """Con TEST_DATABASE_URL en `app`, la fixture se detiene antes de crear la base, de conectarse y de tirar el
    esquema. El puerto 1 no tiene a nadie escuchando: aunque algo se colara, no llegaría a ninguna base."""
    calls = []

    def record(*args, **kwargs):
        calls.append(args)
        raise AssertionError("the fixture connected before it checked the database's name")

    monkeypatch.setattr(conftest, "TEST_DSN", "postgresql://app:app@127.0.0.1:1/app")
    monkeypatch.setattr(psycopg.AsyncConnection, "connect", record)
    monkeypatch.setattr(Store, "open", record)
    with pytest.raises(pytest.exit.Exception) as stop:
        request.getfixturevalue("store")
    assert stop.value.msg == STOP.format("'app'")
    assert calls == []


def test_one_list_of_forbidden_words_for_every_test():
    """A8: una sola lista con las cuatro palabras. Ningún módulo de prueba guarda su propia copia, que se desviaría
    (la de test_web_report.py había perdido las dos últimas)."""
    assert conftest.FORBIDDEN == ("quitafuentes", "jen" + "ga", "get recommended", "perplexity")
    copies = [path.name for path in Path(__file__).parent.glob("test_*.py")
              if re.search(r"^FORBIDDEN\b", path.read_text(encoding="utf-8"), re.M)]
    assert copies == []
