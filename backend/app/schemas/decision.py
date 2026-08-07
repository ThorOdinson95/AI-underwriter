from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DecisionCreate(BaseModel):
    decision: str = Field(min_length=2)
    score: float = Field(ge=0, le=1)
    reason: str = Field(min_length=2)


class DecisionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    application_id: uuid.UUID
    decision: str
    score: float
    reason: str
    created_at: datetime
