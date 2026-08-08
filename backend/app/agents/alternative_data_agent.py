from __future__ import annotations
from app.services.ai_service import UnderwritingInput

class AlternativeDataAgent:
    name = "alternative_data"
    def run(self, profile: UnderwritingInput) -> dict[str, object]:
        trust = profile.device_consistency * .35 + min(profile.email_age_months / 24, 1) * .25 + profile.professional_score * .40
        return {"status": "completed", "alternative_trust_score": round(trust * 100, 2)}
