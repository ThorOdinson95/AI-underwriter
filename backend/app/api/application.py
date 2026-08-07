from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.application import ApplicationCreate, ApplicationRead, ApplicationReportRead
from app.schemas.consent import ConsentCreate, ConsentRead
from app.services.application_service import (
    create_application,
    create_consent,
    get_application_report,
    list_applications,
    list_consents,
)

router = APIRouter(tags=["applications"])


@router.post("/applications", response_model=ApplicationRead, status_code=status.HTTP_201_CREATED)
def create_application_endpoint(
    payload: ApplicationCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> ApplicationRead:
    return create_application(db, current_user.id, payload)


@router.get("/applications", response_model=list[ApplicationRead])
def list_applications_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[ApplicationRead]:
    return list_applications(db, current_user.id)


@router.post("/consents", response_model=ConsentRead, status_code=status.HTTP_201_CREATED)
def create_consent_endpoint(
    payload: ConsentCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> ConsentRead:
    return create_consent(db, current_user.id, payload)


@router.get("/consents", response_model=list[ConsentRead])
def list_consents_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[ConsentRead]:
    return list_consents(db, current_user.id)


@router.get("/applications/{application_id}/report", response_model=ApplicationReportRead)
def get_application_report_endpoint(
    application_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> ApplicationReportRead:
    try:
        return get_application_report(db, current_user.id, application_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
