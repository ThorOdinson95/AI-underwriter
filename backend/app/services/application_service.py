from __future__ import annotations

import json
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.application import UnderwritingApplication
from app.models.consent import Consent
from app.models.decision import ApplicationDecision
from app.models.explanation import ApplicationExplanation
from app.schemas.application import ApplicationCreate, ApplicationRead, ApplicationReportRead
from app.schemas.consent import ConsentCreate, ConsentRead
from app.services.ai_service import UnderwritingInput
from app.agents.manager_agent import ManagerAgent
from app.services.audit_service import log_event, store_encrypted_record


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
    store_encrypted_record(db, user_id, application.id, "application_profile", payload.model_dump())
    log_event(db, user_id, "application.created", application.id, product_type=payload.product_type)

    profile = UnderwritingInput(
        product_type=payload.product_type,
        requested_amount=payload.requested_amount,
        loan_term_months=payload.loan_term_months,
        purpose=payload.purpose,
        monthly_income=payload.monthly_income,
        existing_monthly_debt=payload.existing_monthly_debt,
        credit_score=payload.credit_score,
        employment_months=payload.employment_months,
        email_age_months=payload.email_age_months,
        device_consistency=payload.device_consistency,
        professional_score=payload.professional_score,
    )
    agent_run = ManagerAgent().run(profile)
    ai_result = agent_run.assessment

    decision = ApplicationDecision(
        application_id=application.id,
        decision=ai_result.decision,
        score=ai_result.score,
        reason=ai_result.reason,
    )
    narrative, narrative_source = agent_run.narrative, agent_run.narrative_source
    explanation = ApplicationExplanation(
        application_id=application.id,
        summary=narrative,
        details=json.dumps({
            "risk_score": ai_result.risk_score,
            "fraud_score": ai_result.fraud_score,
            "alternative_trust_score": ai_result.alternative_trust_score,
            "risk_band": ai_result.risk_band,
            "fraud_reasons": ai_result.fraud_reasons,
            "contributing_factors": ai_result.contributing_factors,
            "model_version": ai_result.model_version,
            "narrative_source": narrative_source,
        }),
    )
    db.add(decision)
    db.add(explanation)
    for agent, details in agent_run.stages:
        log_event(db, user_id, f"agent.{agent}.completed", application.id, **details)
    db.commit()
    db.refresh(application)
    return ApplicationRead.model_validate(application)


def list_applications(db: Session, user_id: uuid.UUID) -> list[ApplicationRead]:
    rows = db.scalars(select(UnderwritingApplication).where(UnderwritingApplication.user_id == user_id).order_by(UnderwritingApplication.created_at.desc())).all()
    return [ApplicationRead.model_validate(row) for row in rows]


def create_consent(db: Session, user_id: uuid.UUID, payload: ConsentCreate) -> ConsentRead:
    consent = Consent(
        user_id=user_id,
        consent_type=payload.consent_type,
        granted=payload.granted,
        purpose=payload.purpose,
    )
    db.add(consent)
    log_event(db, user_id, "consent.recorded", consent_type=payload.consent_type, granted=payload.granted)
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

    detail_data: dict[str, object] = {}
    if explanation:
        try:
            detail_data = json.loads(explanation.details)
        except json.JSONDecodeError:
            pass
    agent_events = list_events_for_application(db, user_id, application_id)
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
        risk_score=float(detail_data.get("risk_score", 0)),
        fraud_score=float(detail_data.get("fraud_score", 0)),
        alternative_trust_score=float(detail_data.get("alternative_trust_score", 0)),
        risk_band=str(detail_data.get("risk_band", "pending")),
        fraud_reasons=list(detail_data.get("fraud_reasons", [])),
        contributing_factors=list(detail_data.get("contributing_factors", [])),
        model_version=str(detail_data.get("model_version", "unavailable")),
        narrative_source=str(detail_data.get("narrative_source", "unavailable")),
        agent_events=agent_events,
    )


def list_events_for_application(db: Session, user_id: uuid.UUID, application_id: uuid.UUID) -> list[dict[str, object]]:
    """Return the user-owned orchestration trace, never the raw applicant profile."""
    from app.models.audit import AuditEvent

    rows = db.scalars(
        select(AuditEvent)
        .where(AuditEvent.user_id == user_id, AuditEvent.application_id == application_id)
        .order_by(AuditEvent.created_at.asc())
    ).all()
    trace: list[dict[str, object]] = []
    for row in rows:
        if not row.event_type.startswith("agent."):
            continue
        try:
            details = json.loads(row.details)
        except json.JSONDecodeError:
            details = {}
        trace.append({"event_type": row.event_type, "details": details, "created_at": row.created_at.isoformat()})
    return trace
