from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PullRequestBase(BaseModel):
    number: int = Field(..., gt=0)
    title: str = Field(..., min_length=1, max_length=512)
    description: str | None = None
    author: str = Field(..., min_length=1, max_length=255)

    source_branch: str = Field(..., max_length=255)
    target_branch: str = Field(..., max_length=255)

    state: str = Field(default="open", max_length=50)
    html_url: str = Field(..., max_length=1024)

    additions: int = Field(default=0, ge=0)
    deletions: int = Field(default=0, ge=0)
    changed_files: int = Field(default=0, ge=0)


class PullRequestCreate(PullRequestBase):
    github_pr_id: int = Field(..., gt=0)
    repository_id: UUID


class PullRequestResponse(PullRequestBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    github_pr_id: int
    repository_id: UUID
    created_at: datetime
    updated_at: datetime
