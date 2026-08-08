from __future__ import annotations
from app.services.ai_service import AiDecision, UnderwritingInput, score_application

class RiskPredictionAgent:
    name = "risk_prediction"
    def run(self, profile: UnderwritingInput) -> AiDecision:
        return score_application(profile)
