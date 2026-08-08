from __future__ import annotations
import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict

class AuditEventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    application_id: uuid.UUID | None
    event_type: str
    details: str
    created_at: datetime
