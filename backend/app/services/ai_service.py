from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AiDecision:
    decision: str
    score: float
    reason: str
    explanation: str


def score_application(product_type: str, requested_amount: float, loan_term_months: int, purpose: str) -> AiDecision:
    score = 0.5

    if product_type in {"personal_loan", "auto_loan"}:
        score += 0.1
    if requested_amount <= 20000:
        score += 0.15
    if loan_term_months <= 36:
        score += 0.1
    if purpose in {"debt_consolidation", "vehicle_purchase"}:
        score += 0.1

    if score >= 0.75:
        decision = "approved"
        reason = "The profile aligns with a low-to-moderate lending risk based on amount, term, and purpose."
        explanation = "The AI scoring model favored this application because the requested amount and term remain controlled and the purpose is conventional."
    elif score >= 0.55:
        decision = "review"
        reason = "The profile shows moderate risk and would benefit from manual review."
        explanation = "The AI scoring model flagged a mixed signal profile that should be reviewed by a human analyst."
    else:
        decision = "rejected"
        reason = "The profile exceeds the preferred risk thresholds for automated underwriting."
        explanation = "The AI scoring model rejected this application because the requested amount and structure imply elevated risk."

    return AiDecision(
        decision=decision,
        score=round(score, 2),
        reason=reason,
        explanation=explanation,
    )
