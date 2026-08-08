from __future__ import annotations
from app.ml.preprocessing import FEATURE_NAMES, profile_to_features
from app.services.ai_service import UnderwritingInput

class FeatureEngineeringAgent:
    name = "feature_engineering"
    def run(self, profile: UnderwritingInput) -> dict[str, object]:
        return {"status": "completed", "feature_count": len(FEATURE_NAMES), "features": profile_to_features(profile)}
