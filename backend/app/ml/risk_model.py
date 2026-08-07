from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from app.ml.preprocessing import profile_to_features

if TYPE_CHECKING:
    from app.services.ai_service import UnderwritingInput


ARTIFACT_PATH = Path(__file__).resolve().parents[2] / "artifacts" / "risk_model.joblib"


@dataclass(frozen=True)
class RiskPrediction:
    risk_score: float
    model_version: str


def predict_risk(profile: UnderwritingInput) -> RiskPrediction | None:
    """Load a versioned risk artifact only when one has been trained."""
    if not ARTIFACT_PATH.exists():
        return None
    import joblib

    artifact = joblib.load(ARTIFACT_PATH)
    probability_of_default = float(artifact["model"].predict_proba([profile_to_features(profile)])[0][1])
    return RiskPrediction(
        risk_score=round(probability_of_default * 100, 2),
        model_version=str(artifact["version"]),
    )
