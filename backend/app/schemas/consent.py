from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ConsentCreate(BaseModel):
    consent_type: str = Field(min_length=2)
    granted: bool = True
    purpose: str = Field(min_length=2)


class ConsentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    consent_type: str
    granted: bool
    purpose: str
    created_at: datetime
