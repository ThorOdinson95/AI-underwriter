import os
import uuid

from fastapi.testclient import TestClient

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

from app.main import app


client = TestClient(app)


def test_application_creation_generates_ai_decision_and_explanation() -> None:
    email = f"ai-{uuid.uuid4().hex[:8]}@example.com"

    register_response = client.post(
        "/api/auth/register",
        json={
            "email": email,
            "password": "StrongPass123!",
            "full_name": "AI User",
            "role": "customer",
        },
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/api/auth/login",
        json={"email": email, "password": "StrongPass123!"},
    )
    assert login_response.status_code == 200

    headers = {"Authorization": f"Bearer {login_response.json()['access_token']}"}
    application_response = client.post(
        "/api/applications",
        headers=headers,
        json={
            "product_type": "personal_loan",
            "requested_amount": 15000,
            "loan_term_months": 24,
            "purpose": "debt_consolidation",
        },
    )
    assert application_response.status_code == 201

    summary_response = client.get("/api/dashboard/summary", headers=headers)
    assert summary_response.status_code == 200
    assert summary_response.json()["applications_total"] == 1

    report_response = client.get(f"/api/applications/{application_response.json()['id']}/report", headers=headers)
    assert report_response.status_code == 200
    report = report_response.json()
    assert 0 <= report["risk_score"] <= 100
    assert 0 <= report["fraud_score"] <= 100
    assert 0 <= report["alternative_trust_score"] <= 100
    assert report["model_version"]
