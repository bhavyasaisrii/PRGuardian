from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class RepositoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    full_name: str = Field(..., min_length=1, max_length=512)
    owner: str = Field(..., min_length=1, max_length=255)
    default_branch: str = Field(default="main", max_length=255)
    html_url: str = Field(..., max_length=1024)
    is_private: bool = False


class RepositoryCreate(RepositoryBase):
    github_repo_id: int = Field(..., gt=0)
    installation_id: int | None = Field(default=None, gt=0)


class RepositoryResponse(RepositoryBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    github_repo_id: int
    installation_id: int | None
    created_at: datetime
    updated_at: datetime
