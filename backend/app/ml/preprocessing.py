from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.services.ai_service import UnderwritingInput


FEATURE_NAMES = (
    "debt_to_income",
    "loan_to_income",
    "loan_term_months",
    "credit_score_normalized",
    "employment_months",
    "email_age_months",
    "device_consistency",
    "professional_score",
)


def profile_to_features(profile: UnderwritingInput) -> list[float]:
    """Create a stable feature vector shared by training and inference."""
    monthly_income = max(profile.monthly_income, 1.0)
    instalment = profile.requested_amount / max(profile.loan_term_months, 1)
    return [
        (profile.existing_monthly_debt + instalment) / monthly_income,
        profile.requested_amount / (monthly_income * 12),
        float(profile.loan_term_months),
        ((profile.credit_score or 650) - 300) / 550,
        float(profile.employment_months),
        float(profile.email_age_months),
        profile.device_consistency,
        profile.professional_score,
    ]
