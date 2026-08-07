from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ExplanationCreate(BaseModel):
    summary: str = Field(min_length=2)
    details: dict[str, Any] = Field(default_factory=dict)


class ExplanationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    application_id: uuid.UUID
    summary: str
    details: str
    created_at: datetime
