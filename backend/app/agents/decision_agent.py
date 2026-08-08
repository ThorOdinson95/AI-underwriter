from __future__ import annotations
from app.services.ai_service import AiDecision
class DecisionAgent:
    name = "decision"
    def run(self, result: AiDecision) -> dict[str, object]:
        return {"status": "completed", "decision": result.decision, "reason": result.reason}
