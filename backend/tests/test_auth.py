import os

from fastapi.testclient import TestClient

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

from app.main import app


client = TestClient(app)


def test_register_login_and_me_flow() -> None:
    register_response = client.post(
        "/api/auth/register",
        json={
            "email": "demo@example.com",
            "password": "StrongPass123!",
            "full_name": "Demo User",
            "role": "customer",
        },
    )

    assert register_response.status_code == 201
    assert register_response.json()["email"] == "demo@example.com"

    login_response = client.post(
        "/api/auth/login",
        json={"email": "demo@example.com", "password": "StrongPass123!"},
    )

    assert login_response.status_code == 200
    assert "access_token" in login_response.json()
    assert "refresh_token" in login_response.json()

    headers = {"Authorization": f"Bearer {login_response.json()['access_token']}"}
    me_response = client.get("/api/auth/me", headers=headers)

    assert me_response.status_code == 200
    assert me_response.json()["email"] == "demo@example.com"
