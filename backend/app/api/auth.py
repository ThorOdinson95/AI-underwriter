from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.user import TokenPair, UserCreate, UserLogin, UserRead
from app.services.auth_service import login_user, register_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate, db: Annotated[Session, Depends(get_db)]) -> UserRead:
    try:
        return register_user(db, payload)
    except HTTPException:
        raise


@router.post("/login", response_model=TokenPair)
async def login(payload: UserLogin, db: Annotated[Session, Depends(get_db)]) -> TokenPair:
    return login_user(db, payload)


@router.get("/me", response_model=UserRead)
async def me(current_user: Annotated[User, Depends(get_current_user)]) -> UserRead:
    return UserRead.model_validate(current_user)
