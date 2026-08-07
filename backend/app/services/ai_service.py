from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class UnderwritingInput:
    product_type: str
    requested_amount: float
    loan_term_months: int
    purpose: str
    monthly_income: float
    existing_monthly_debt: float
    credit_score: int | None
    employment_months: int
    email_age_months: int
    device_consistency: float
    professional_score: float


@dataclass
class AiDecision:
    decision: str
    score: float
    reason: str
    explanation: str
    risk_score: float
    fraud_score: float
    alternative_trust_score: float
    risk_band: str
    fraud_reasons: list[str]
    contributing_factors: list[str]
    model_version: str


def score_application(profile: UnderwritingInput) -> AiDecision:
    """Deterministic, explainable baseline used until a trained model is deployed.

    The model boundary is deliberately here: a versioned XGBoost model can replace
    this function without changing the API, persistence layer, or dashboard.
    """
    instalment = profile.requested_amount / max(profile.loan_term_months, 1)
    debt_to_income = (profile.existing_monthly_debt + instalment) / profile.monthly_income
    credit_risk = 0.45 if profile.credit_score is None else max(0, min(1, (760 - profile.credit_score) / 460))
    employment_risk = max(0, min(1, (24 - profile.employment_months) / 24))
    trust = (profile.device_consistency * 0.35 + min(profile.email_age_months / 24, 1) * 0.25 + profile.professional_score * 0.40)
    fraud_reasons: list[str] = []
    fraud = 8.0
    if profile.email_age_months < 3:
        fraud += 28
        fraud_reasons.append("Email account is less than three months old")
    if profile.device_consistency < 0.45:
        fraud += 32
        fraud_reasons.append("Device activity is inconsistent")
    if profile.employment_months < 3 and profile.requested_amount > profile.monthly_income * 8:
        fraud += 22
        fraud_reasons.append("Requested amount is high for stated employment history")
    fraud = min(100, fraud)
    risk = min(100, max(0, 100 * (0.45 * debt_to_income + 0.25 * credit_risk + 0.15 * employment_risk + 0.15 * (1 - trust)) + fraud * 0.18))
    factors = [f"Debt-to-income ratio: {debt_to_income:.0%}", f"Alternative trust score: {trust * 100:.0f}/100"]
    if profile.credit_score is not None:
        factors.append(f"Credit score considered: {profile.credit_score}")
    model_version = "explainable-baseline-1.0"
    # Artifacts are loaded lazily so the application remains operational before
    # model training and during a controlled model rollback.
    from app.ml.fraud_model import predict_fraud
    from app.ml.risk_model import predict_risk

    risk_prediction = predict_risk(profile)
    fraud_prediction = predict_fraud(profile)
    if risk_prediction:
        risk = risk_prediction.risk_score
        factors.append("Risk score produced by the deployed ML model")
        model_version = f"risk:{risk_prediction.model_version}"
    if fraud_prediction:
        # Rules remain a safety floor; anomaly detection supplements them.
        fraud = max(fraud, fraud_prediction.score)
        factors.append("Fraud anomaly score produced by the deployed ML model")
        model_version = f"{model_version};fraud:{fraud_prediction.model_version}"

    if risk < 35 and fraud < 20:
        decision, band = "approved", "low"
        reason = "Low affordability risk and no material fraud signals were detected."
    elif fraud > 70 or risk > 80:
        decision, band = "rejected", "high"
        reason = "Risk or fraud signals exceed the automated underwriting threshold."
    else:
        decision, band = "review", "moderate"
        reason = "The application needs a human review because affordability or trust signals are mixed."
    explanation = f"{reason} The assessment uses repayment capacity, credit data when provided, employment stability, and consented alternative-data signals; it does not use protected attributes."
    return AiDecision(decision, round(100 - risk, 2), reason, explanation, round(risk, 2), round(fraud, 2), round(trust * 100, 2), band, fraud_reasons, factors, model_version)
