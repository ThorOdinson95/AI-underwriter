from __future__ import annotations
from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.audit import AuditEventRead
from app.services.audit_service import list_events, storage_summary

router = APIRouter(prefix="/records", tags=["records"])

@router.get("/events", response_model=list[AuditEventRead])
def events(db: Annotated[Session, Depends(get_db)], current_user: Annotated[User, Depends(get_current_user)]) -> list[AuditEventRead]:
    return list_events(db, current_user.id)


@router.get("/storage")
def storage(db: Annotated[Session, Depends(get_db)], current_user: Annotated[User, Depends(get_current_user)]) -> dict[str, int]:
    return storage_summary(db, current_user.id)
