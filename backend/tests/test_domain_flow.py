import os
import uuid

from fastapi.testclient import TestClient

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

from app.main import app


client = TestClient(app)


def test_application_and_consent_flow() -> None:
    email = f"domain-{uuid.uuid4().hex[:8]}@example.com"

    register_response = client.post(
        "/api/auth/register",
        json={
            "email": email,
            "password": "StrongPass123!",
            "full_name": "Domain User",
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

    app_response = client.post(
        "/api/applications",
        headers=headers,
        json={
            "product_type": "personal_loan",
            "requested_amount": 15000,
            "loan_term_months": 24,
            "purpose": "debt_consolidation",
        },
    )
    assert app_response.status_code == 201
    assert app_response.json()["product_type"] == "personal_loan"
    assert app_response.json()["status"] == "draft"

    list_response = client.get("/api/applications", headers=headers)
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1

    consent_response = client.post(
        "/api/consents",
        headers=headers,
        json={
            "consent_type": "data_share",
            "granted": True,
            "purpose": "risk_assessment",
        },
    )
    assert consent_response.status_code == 201
    assert consent_response.json()["consent_type"] == "data_share"
    assert consent_response.json()["granted"] is True

    consent_list_response = client.get("/api/consents", headers=headers)
    assert consent_list_response.status_code == 200
    assert len(consent_list_response.json()) == 1


def test_decision_explanation_and_dashboard_flow() -> None:
    email = f"dashboard-{uuid.uuid4().hex[:8]}@example.com"

    register_response = client.post(
        "/api/auth/register",
        json={
            "email": email,
            "password": "StrongPass123!",
            "full_name": "Dashboard User",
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
            "product_type": "auto_loan",
            "requested_amount": 12000,
            "loan_term_months": 36,
            "purpose": "vehicle_purchase",
        },
    )
    assert application_response.status_code == 201
    application_id = application_response.json()["id"]

    decision_response = client.post(
        f"/api/applications/{application_id}/decision",
        headers=headers,
        json={"decision": "approved", "score": 0.87, "reason": "Strong repayment capacity"},
    )
    assert decision_response.status_code == 201
    assert decision_response.json()["decision"] == "approved"

    explanation_response = client.post(
        f"/api/applications/{application_id}/explanations",
        headers=headers,
        json={"summary": "Approved due to stable income and low debt burden", "details": {"income": "stable", "debt_ratio": "low"}},
    )
    assert explanation_response.status_code == 201
    assert explanation_response.json()["summary"].startswith("Approved")

    dashboard_response = client.get("/api/dashboard/summary", headers=headers)
    assert dashboard_response.status_code == 200
    assert dashboard_response.json()["applications_total"] == 1
    assert dashboard_response.json()["approved_count"] == 1

    report_response = client.get(f"/api/applications/{application_id}/report", headers=headers)
    assert report_response.status_code == 200
    assert report_response.json()["decision"] == "approved"
    assert report_response.json()["explanation_summary"].startswith("Approved")
