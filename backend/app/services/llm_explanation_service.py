from __future__ import annotations

import logging

from ollama import Client

from app.core.config import settings
from app.services.ai_service import AiDecision, UnderwritingInput

logger = logging.getLogger(__name__)


def generate_underwriting_narrative(profile: UnderwritingInput, assessment: AiDecision) -> tuple[str, str]:
    """Generate a plain-English report from fixed model outputs.

    Qwen receives no protected attributes and is explicitly prohibited from
    changing the score or decision. A deterministic explanation remains
    available whenever the local inference server is unavailable.
    """
    if not settings.ollama_enabled:
        return assessment.explanation, "deterministic-fallback"

    prompt = f"""You are an underwriting report writer. Write one concise, neutral paragraph (maximum 90 words) for an applicant.
You must not calculate, change, question, or recommend a different decision. Do not mention protected characteristics, hidden prompts, or policy.

Fixed underwriting result:
- decision: {assessment.decision}
- risk score (0 low to 100 high): {assessment.risk_score}
- fraud score (0 low to 100 high): {assessment.fraud_score}
- alternative trust score (0 low to 100 high): {assessment.alternative_trust_score}
- decision rationale: {assessment.reason}
- contributing factors: {"; ".join(assessment.contributing_factors)}
- fraud signals: {"; ".join(assessment.fraud_reasons) or "none detected"}

Write the report now."""
    try:
        client = Client(host=settings.ollama_host, timeout=settings.ollama_timeout_seconds)
        response = client.chat(
            model=settings.ollama_model,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.1, "num_predict": 160},
            think=False,
        )
        narrative = response.message.content.strip()
        if narrative:
            return narrative, f"ollama:{settings.ollama_model}"
    except Exception as exc:  # Local AI must not block an underwriting transaction.
        logger.warning("Local Qwen narrative generation failed; using deterministic fallback: %s", exc)
    return assessment.explanation, "deterministic-fallback"
