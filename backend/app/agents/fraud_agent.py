from __future__ import annotations
from app.services.ai_service import AiDecision

class FraudDetectionAgent:
    name = "fraud_detection"
    def run(self, result: AiDecision) -> dict[str, object]:
        return {"status": "completed", "fraud_score": result.fraud_score, "signals": result.fraud_reasons}
