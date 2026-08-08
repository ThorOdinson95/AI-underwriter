"""Read-only operational checks for the customer dashboard and deployments."""
from __future__ import annotations

import httpx
from time import monotonic
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.ml.fraud_model import ARTIFACT_PATH as FRAUD_ARTIFACT
from app.ml.risk_model import ARTIFACT_PATH as RISK_ARTIFACT
from app.utils.encryption import decrypt_value, encrypt_value

_ollama_cache: tuple[float, dict[str, object]] | None = None
_OLLAMA_CACHE_SECONDS = 20.0


def _status(ok: bool, detail: str) -> dict[str, object]:
    return {"status": "operational" if ok else "unavailable", "detail": detail}


async def get_system_status(db: Session) -> dict[str, dict[str, object]]:
    """Check capabilities without returning secrets, prompts, or applicant data."""
    try:
        db.execute(text("SELECT 1"))
        database = _status(True, "User-scoped storage is reachable")
    except Exception:
        database = _status(False, "Database connection check failed")

    try:
        encrypted = encrypt_value("status-check")
        encryption = _status(decrypt_value(encrypted) == "status-check", "Fernet encryption and decryption verified")
    except Exception:
        encryption = _status(False, "Encryption key configuration could not be verified")

    ml_ready = RISK_ARTIFACT.exists() and FRAUD_ARTIFACT.exists()
    ml = _status(ml_ready, "Risk and fraud model artifacts loaded" if ml_ready else "Train ML artifacts before production use")
    agents = _status(True, "Manager coordinates validation, privacy, features, alternative data, ML, fraud, explanation, and decision agents")
    ollama = await _ollama_status()
    return {"database": database, "encryption": encryption, "ml": ml, "agents": agents, "ollama": ollama}


async def _ollama_status() -> dict[str, object]:
    global _ollama_cache
    if _ollama_cache and monotonic() - _ollama_cache[0] < _OLLAMA_CACHE_SECONDS:
        return _ollama_cache[1]
    if not settings.ollama_enabled:
        result = _status(False, "Disabled by OLLAMA_ENABLED; deterministic explanation fallback is active")
        _ollama_cache = (monotonic(), result)
        return result
    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            response = await client.get(f"{settings.ollama_host.rstrip('/')}/api/tags")
            response.raise_for_status()
        names = {item.get("name") for item in response.json().get("models", [])}
        ready = settings.ollama_model in names or f"{settings.ollama_model}:latest" in names
        result = _status(ready, f"Local model {settings.ollama_model} is available" if ready else f"Model {settings.ollama_model} is not installed")
    except (httpx.HTTPError, ValueError):
        result = _status(False, "Ollama service is not reachable; deterministic explanation fallback is active")
    _ollama_cache = (monotonic(), result)
    return result
