from fastapi.testclient import TestClient
from app.config import Settings
from app.web.main import create_app

def test_healthz():
    assert TestClient(create_app(Settings(_env_file=None))).get("/healthz").json() == {"ok": True}

def test_healthz_answers_head_too():
    # R76 revertido: un monitor de disponibilidad o `curl -I` piden HEAD, y un 405 parecería una caída.
    r = TestClient(create_app(Settings(_env_file=None))).head("/healthz")
    assert r.status_code == 200 and r.headers["content-type"] == "application/json"
