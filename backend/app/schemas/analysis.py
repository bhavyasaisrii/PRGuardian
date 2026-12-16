from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AnalysisBase(BaseModel):
    status: str = Field(default="pending", max_length=50)
    risk_score: int | None = Field(default=None, ge=0, le=100)
    risk_level: str | None = Field(default=None, max_length=50)
    summary: str | None = None
    findings: list[dict] | None = None
    ai_review: str | None = None


class AnalysisCreate(BaseModel):
    pull_request_id: UUID


class AnalysisResponse(AnalysisBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    pull_request_id: UUID
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
