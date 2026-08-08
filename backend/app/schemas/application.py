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
    monthly_income: float = Field(default=5000, gt=0, description="Verified or self-reported monthly income")
    existing_monthly_debt: float = Field(default=0, ge=0)
    credit_score: int | None = Field(default=None, ge=300, le=850)
    employment_months: int = Field(default=24, ge=0)
    email_age_months: int = Field(default=24, ge=0)
    device_consistency: float = Field(default=0.9, ge=0, le=1)
    professional_score: float = Field(default=0.7, ge=0, le=1)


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
    risk_score: float = 0
    fraud_score: float = 0
    alternative_trust_score: float = 0
    risk_band: str = "pending"
    fraud_reasons: list[str] = Field(default_factory=list)
    contributing_factors: list[str] = Field(default_factory=list)
    model_version: str = "unavailable"
    narrative_source: str = "unavailable"
    agent_events: list[dict[str, object]] = Field(default_factory=list)
