from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.decision import DecisionCreate, DecisionRead
from app.schemas.explanation import ExplanationCreate, ExplanationRead
from app.services.decision_service import create_decision, create_explanation, dashboard_summary

router = APIRouter(tags=["dashboard"])


@router.post("/applications/{application_id}/decision", response_model=DecisionRead, status_code=status.HTTP_201_CREATED)
def create_decision_endpoint(
    application_id: uuid.UUID,
    payload: DecisionCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> DecisionRead:
    try:
        return create_decision(db, application_id, current_user.id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/applications/{application_id}/explanations", response_model=ExplanationRead, status_code=status.HTTP_201_CREATED)
def create_explanation_endpoint(
    application_id: uuid.UUID,
    payload: ExplanationCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> ExplanationRead:
    try:
        return create_explanation(db, application_id, current_user.id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.get("/dashboard/summary")
def dashboard_summary_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> dict[str, int]:
    return dashboard_summary(db, current_user.id)
