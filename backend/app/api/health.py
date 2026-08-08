from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.services.system_status_service import get_system_status

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "backend"}


@router.get("/system/status")
async def system_status(db: Annotated[Session, Depends(get_db)]) -> dict[str, dict[str, object]]:
    return await get_system_status(db)
