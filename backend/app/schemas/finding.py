from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class FindingBase(BaseModel):
    category: str = Field(..., min_length=1, max_length=100)
    severity: str = Field(..., min_length=1, max_length=50)
    title: str = Field(..., min_length=1, max_length=512)
    description: str

    file_path: str | None = Field(default=None, max_length=1024)
    line_number: int | None = Field(default=None, ge=1)

    code_snippet: str | None = None
    recommendation: str | None = None
    suggested_fix: str | None = None

    rule_id: str | None = Field(default=None, max_length=255)
    source: str = Field(..., min_length=1, max_length=100)


class FindingCreate(FindingBase):
    analysis_id: UUID


class FindingResponse(FindingBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    analysis_id: UUID
    created_at: datetime
