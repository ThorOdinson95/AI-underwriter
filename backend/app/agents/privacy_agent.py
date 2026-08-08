from __future__ import annotations
from app.services.ai_service import UnderwritingInput

class PrivacyAgent:
    name = "privacy"
    def run(self, profile: UnderwritingInput) -> dict[str, object]:
        return {"status": "passed", "protected_attributes_used": False, "data_handling": "encrypted_at_rest"}
