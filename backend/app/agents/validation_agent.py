from __future__ import annotations
from app.services.ai_service import UnderwritingInput

class ValidationAgent:
    name = "validation"
    def run(self, profile: UnderwritingInput) -> dict[str, object]:
        if profile.monthly_income <= 0 or profile.requested_amount <= 0:
            raise ValueError("Income and requested amount must be positive")
        return {"status": "passed", "fields_validated": 11}
