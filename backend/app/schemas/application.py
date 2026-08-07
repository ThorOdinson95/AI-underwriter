from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ApplicationStatus = Literal["draft", "submitted", "approved", "rejected"]


class ApplicationCreate(BaseModel):
    product_type: str = Field(min_length=2)
    requested_amount: float = Field(gt=0)
    loan_term_months: int = Field(gt=0)
    purpose: str = Field(min_length=2)


class ApplicationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    product_type: str
    requested_amount: float
    loan_term_months: int
    purpose: str
    status: ApplicationStatus
    created_at: datetime
    updated_at: datetime


class ApplicationReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    product_type: str
    requested_amount: float
    loan_term_months: int
    purpose: str
    status: ApplicationStatus
    created_at: datetime
    updated_at: datetime
    decision: str
    score: float
    reason: str
    explanation_summary: str
    explanation_details: str
