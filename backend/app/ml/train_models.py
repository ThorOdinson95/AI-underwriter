"""Train local underwriting artifacts using reproducible synthetic data.

Run from backend: python -m app.ml.train_models
Artifacts are intentionally excluded from source control and must be promoted
through normal model-validation and approval processes.
"""
from __future__ import annotations

from pathlib import Path


def build_synthetic_training_data(rows: int = 20_000, seed: int = 42):
    import numpy as np

    rng = np.random.default_rng(seed)
    income = rng.lognormal(mean=8.45, sigma=0.48, size=rows)
    amount = income * rng.uniform(1.0, 16.0, size=rows)
    term = rng.choice([12, 24, 36, 48, 60], size=rows, p=[.12, .26, .31, .19, .12])
    debt = income * rng.uniform(0, .65, size=rows)
    credit = np.clip(rng.normal(670, 85, rows), 300, 850)
    employment = np.clip(rng.gamma(3.2, 13, rows), 0, 240)
    email_age = np.clip(rng.gamma(2.5, 14, rows), 0, 180)
    device = np.clip(rng.beta(8, 2, rows), 0, 1)
    professional = np.clip(rng.beta(6, 3, rows), 0, 1)
    instalment = amount / term
    dti = (debt + instalment) / income
    features = np.column_stack((dti, amount / (income * 12), term, (credit - 300) / 550, employment, email_age, device, professional))
    default_probability = 1 / (1 + np.exp(-(-4.0 + 3.2 * dti + .8 * amount / (income * 12) - 2.1 * ((credit - 300) / 550) - .02 * employment - 1.2 * device - .9 * professional)))
    labels = rng.binomial(1, np.clip(default_probability, .01, .95))
    return features, labels


def train() -> None:
    import joblib
    from sklearn.ensemble import HistGradientBoostingClassifier, IsolationForest

    from app.ml.preprocessing import FEATURE_NAMES

    features, labels = build_synthetic_training_data()
    risk_model = HistGradientBoostingClassifier(max_iter=200, learning_rate=.06, max_leaf_nodes=20, random_state=42).fit(features, labels)
    fraud_model = IsolationForest(n_estimators=250, contamination=.08, random_state=42).fit(features)
    scores = fraud_model.decision_function(features)
    artifacts = Path(__file__).resolve().parents[2] / "artifacts"
    artifacts.mkdir(exist_ok=True)
    version = "synthetic-ml-1.0"
    joblib.dump({"model": risk_model, "version": version, "feature_names": FEATURE_NAMES}, artifacts / "risk_model.joblib")
    joblib.dump({"model": fraud_model, "version": version, "feature_names": FEATURE_NAMES, "score_range": (float(scores.min()), float(scores.max()))}, artifacts / "fraud_model.joblib")
    print(f"Trained and saved {version} artifacts to {artifacts}")


if __name__ == "__main__":
    train()
