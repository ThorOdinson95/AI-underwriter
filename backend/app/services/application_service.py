from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.application import UnderwritingApplication
from app.models.consent import Consent
from app.models.decision import ApplicationDecision
from app.models.explanation import ApplicationExplanation
from app.schemas.application import ApplicationCreate, ApplicationRead, ApplicationReportRead
from app.schemas.consent import ConsentCreate, ConsentRead
from app.services.ai_service import score_application


def create_application(db: Session, user_id: uuid.UUID, payload: ApplicationCreate) -> ApplicationRead:
    application = UnderwritingApplication(
        user_id=user_id,
        product_type=payload.product_type,
        requested_amount=payload.requested_amount,
        loan_term_months=payload.loan_term_months,
        purpose=payload.purpose,
    )
    db.add(application)
    db.flush()

    ai_result = score_application(
        product_type=payload.product_type,
        requested_amount=payload.requested_amount,
        loan_term_months=payload.loan_term_months,
        purpose=payload.purpose,
    )

    decision = ApplicationDecision(
        application_id=application.id,
        decision=ai_result.decision,
        score=ai_result.score,
        reason=ai_result.reason,
    )
    explanation = ApplicationExplanation(
        application_id=application.id,
        summary=ai_result.explanation,
        details=f"product_type={payload.product_type};purpose={payload.purpose}",
    )
    db.add(decision)
    db.add(explanation)
    db.commit()
    db.refresh(application)
    return ApplicationRead.model_validate(application)


def list_applications(db: Session, user_id: uuid.UUID) -> list[ApplicationRead]:
    rows = db.scalars(select(UnderwritingApplication).where(UnderwritingApplication.user_id == user_id)).all()
    return [ApplicationRead.model_validate(row) for row in rows]


def create_consent(db: Session, user_id: uuid.UUID, payload: ConsentCreate) -> ConsentRead:
    consent = Consent(
        user_id=user_id,
        consent_type=payload.consent_type,
        granted=payload.granted,
        purpose=payload.purpose,
    )
    db.add(consent)
    db.commit()
    db.refresh(consent)
    return ConsentRead.model_validate(consent)


def list_consents(db: Session, user_id: uuid.UUID) -> list[ConsentRead]:
    rows = db.scalars(select(Consent).where(Consent.user_id == user_id)).all()
    return [ConsentRead.model_validate(row) for row in rows]


def get_application_report(db: Session, user_id: uuid.UUID, application_id: uuid.UUID) -> ApplicationReportRead:
    application = db.scalar(
        select(UnderwritingApplication).where(
            UnderwritingApplication.id == application_id,
            UnderwritingApplication.user_id == user_id,
        )
    )
    if application is None:
        raise ValueError("Application not found")

    decision = db.scalar(select(ApplicationDecision).where(ApplicationDecision.application_id == application_id))
    explanation = db.scalar(select(ApplicationExplanation).where(ApplicationExplanation.application_id == application_id))

    return ApplicationReportRead(
        id=application.id,
        user_id=application.user_id,
        product_type=application.product_type,
        requested_amount=application.requested_amount,
        loan_term_months=application.loan_term_months,
        purpose=application.purpose,
        status=application.status,
        created_at=application.created_at,
        updated_at=application.updated_at,
        decision=decision.decision if decision else "pending",
        score=decision.score if decision else 0.0,
        reason=decision.reason if decision else "No decision generated yet",
        explanation_summary=explanation.summary if explanation else "No explanation generated yet",
        explanation_details=explanation.details if explanation else "",
    )
