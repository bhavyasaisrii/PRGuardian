from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import Repository
from app.schemas import RepositoryCreate, RepositoryResponse


router = APIRouter(
    prefix="/repositories",
    tags=["Repositories"],
)


@router.post(
    "/",
    response_model=RepositoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_repository(
    repository_data: RepositoryCreate,
    db: Session = Depends(get_db),
):
    existing_repository = db.scalar(
        select(Repository).where(
            Repository.github_repo_id == repository_data.github_repo_id
        )
    )

    if existing_repository:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Repository is already registered.",
        )

    repository = Repository(**repository_data.model_dump())

    db.add(repository)
    db.commit()
    db.refresh(repository)

    return repository


@router.get("/", response_model=list[RepositoryResponse])
def list_repositories(
    db: Session = Depends(get_db),
):
    statement = select(Repository).order_by(Repository.created_at.desc())

    return db.scalars(statement).all()


@router.get("/{repository_id}", response_model=RepositoryResponse)
def get_repository(
    repository_id: UUID,
    db: Session = Depends(get_db),
):
    repository = db.get(Repository, repository_id)

    if repository is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found.",
        )

    return repository


@router.delete("/{repository_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_repository(
    repository_id: UUID,
    db: Session = Depends(get_db),
):
    repository = db.get(Repository, repository_id)

    if repository is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found.",
        )

    db.delete(repository)
    db.commit()

    return None
