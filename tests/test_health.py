from fastapi.testclient import TestClient
from app.config import Settings
from app.web.main import create_app

def test_healthz():
    assert TestClient(create_app(Settings(_env_file=None))).get("/healthz").json() == {"ok": True}
