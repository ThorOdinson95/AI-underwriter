from __future__ import annotations
from app.services.ai_service import AiDecision, UnderwritingInput
from app.services.llm_explanation_service import generate_underwriting_narrative

class ExplanationAgent:
    name = "explanation"
    def run(self, profile: UnderwritingInput, result: AiDecision) -> tuple[str, str]:
        return generate_underwriting_narrative(profile, result)
