from __future__ import annotations
import json, uuid
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.models.audit import AuditEvent, EncryptedRecord
from app.schemas.audit import AuditEventRead
from app.utils.encryption import encrypt_value

def log_event(db: Session, user_id: uuid.UUID, event_type: str, application_id: uuid.UUID | None = None, **details: object) -> None:
    db.add(AuditEvent(user_id=user_id, application_id=application_id, event_type=event_type, details=json.dumps(details, default=str)))

def store_encrypted_record(db: Session, user_id: uuid.UUID, application_id: uuid.UUID, record_type: str, payload: dict[str, object]) -> None:
    db.add(EncryptedRecord(user_id=user_id, application_id=application_id, record_type=record_type, ciphertext=encrypt_value(json.dumps(payload))))

def list_events(db: Session, user_id: uuid.UUID) -> list[AuditEventRead]:
    rows = db.scalars(select(AuditEvent).where(AuditEvent.user_id == user_id).order_by(AuditEvent.created_at.desc()).limit(100)).all()
    return [AuditEventRead.model_validate(row) for row in rows]


def storage_summary(db: Session, user_id: uuid.UUID) -> dict[str, int]:
    """Expose user-owned persistence counts without returning encrypted plaintext."""
    application_count = db.scalar(select(func.count()).select_from(AuditEvent).where(AuditEvent.user_id == user_id))
    encrypted_count = db.scalar(select(func.count()).select_from(EncryptedRecord).where(EncryptedRecord.user_id == user_id))
    return {
        "audit_events": int(application_count or 0),
        "encrypted_records": int(encrypted_count or 0),
    }
