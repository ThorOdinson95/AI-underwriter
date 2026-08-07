from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from app.ml.preprocessing import profile_to_features

if TYPE_CHECKING:
    from app.services.ai_service import UnderwritingInput


ARTIFACT_PATH = Path(__file__).resolve().parents[2] / "artifacts" / "fraud_model.joblib"


@dataclass(frozen=True)
class FraudPrediction:
    score: float
    model_version: str


def predict_fraud(profile: UnderwritingInput) -> FraudPrediction | None:
    if not ARTIFACT_PATH.exists():
        return None
    import joblib

    artifact = joblib.load(ARTIFACT_PATH)
    normality = float(artifact["model"].decision_function([profile_to_features(profile)])[0])
    lower, upper = artifact["score_range"]
    anomaly_score = 100 * (upper - normality) / max(upper - lower, 1e-8)
    return FraudPrediction(score=round(min(100, max(0, anomaly_score)), 2), model_version=str(artifact["version"]))
