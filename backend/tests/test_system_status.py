import os

from fastapi.testclient import TestClient

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("OLLAMA_ENABLED", "false")

from app.main import app


def test_system_status_exposes_all_underwriting_flows() -> None:
    response = TestClient(app).get("/api/system/status")

    assert response.status_code == 200
    payload = response.json()
    assert set(payload) == {"database", "encryption", "ml", "agents", "ollama"}
    assert payload["encryption"]["status"] == "operational"
    assert payload["agents"]["status"] == "operational"
