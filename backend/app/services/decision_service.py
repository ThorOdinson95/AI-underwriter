from __future__ import annotations

import json
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.decision import ApplicationDecision
from app.models.explanation import ApplicationExplanation
from app.models.application import UnderwritingApplication
from app.schemas.decision import DecisionCreate, DecisionRead
from app.schemas.explanation import ExplanationCreate, ExplanationRead


def create_decision(db: Session, application_id: uuid.UUID, user_id: uuid.UUID, payload: DecisionCreate) -> DecisionRead:
    application = db.scalar(select(UnderwritingApplication).where(UnderwritingApplication.id == application_id, UnderwritingApplication.user_id == user_id))
    if application is None:
        raise ValueError("Application not found")

    existing = db.scalar(select(ApplicationDecision).where(ApplicationDecision.application_id == application_id))
    if existing is not None:
        existing.decision = payload.decision
        existing.score = payload.score
        existing.reason = payload.reason
        db.commit()
        db.refresh(existing)
        return DecisionRead.model_validate(existing)

    decision = ApplicationDecision(
        application_id=application_id,
        decision=payload.decision,
        score=payload.score,
        reason=payload.reason,
    )
    db.add(decision)
    db.commit()
    db.refresh(decision)
    return DecisionRead.model_validate(decision)


def create_explanation(db: Session, application_id: uuid.UUID, user_id: uuid.UUID, payload: ExplanationCreate) -> ExplanationRead:
    application = db.scalar(select(UnderwritingApplication).where(UnderwritingApplication.id == application_id, UnderwritingApplication.user_id == user_id))
    if application is None:
        raise ValueError("Application not found")

    existing = db.scalar(select(ApplicationExplanation).where(ApplicationExplanation.application_id == application_id))
    if existing is not None:
        existing.summary = payload.summary
        existing.details = json.dumps(payload.details)
        db.commit()
        db.refresh(existing)
        return ExplanationRead.model_validate(existing)

    explanation = ApplicationExplanation(
        application_id=application_id,
        summary=payload.summary,
        details=json.dumps(payload.details),
    )
    db.add(explanation)
    db.commit()
    db.refresh(explanation)
    return ExplanationRead.model_validate(explanation)


def dashboard_summary(db: Session, user_id: uuid.UUID) -> dict[str, int]:
    applications = db.scalars(select(UnderwritingApplication).where(UnderwritingApplication.user_id == user_id)).all()
    decisions = db.scalars(select(ApplicationDecision).join(UnderwritingApplication).where(UnderwritingApplication.user_id == user_id)).all()
    approved_count = sum(1 for decision in decisions if decision.decision == "approved")
    return {
        "applications_total": len(applications),
        "approved_count": approved_count,
    }
