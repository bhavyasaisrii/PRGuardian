from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import PullRequest, Repository
from app.schemas import PullRequestCreate, PullRequestResponse


router = APIRouter(
    prefix="/pull-requests",
    tags=["Pull Requests"],
)


@router.post(
    "/",
    response_model=PullRequestResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_pull_request(
    pr_data: PullRequestCreate,
    db: Session = Depends(get_db),
):
    repository = db.get(Repository, pr_data.repository_id)

    if repository is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found.",
        )

    existing_pr = db.scalar(
        select(PullRequest).where(
            PullRequest.github_pr_id == pr_data.github_pr_id
        )
    )

    if existing_pr:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Pull request is already registered.",
        )

    pull_request = PullRequest(**pr_data.model_dump())

    db.add(pull_request)
    db.commit()
    db.refresh(pull_request)

    return pull_request


@router.get(
    "/repository/{repository_id}",
    response_model=list[PullRequestResponse],
)
def list_repository_pull_requests(
    repository_id: UUID,
    db: Session = Depends(get_db),
):
    repository = db.get(Repository, repository_id)

    if repository is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found.",
        )

    statement = (
        select(PullRequest)
        .where(PullRequest.repository_id == repository_id)
        .order_by(PullRequest.created_at.desc())
    )

    return db.scalars(statement).all()


@router.get("/{pull_request_id}", response_model=PullRequestResponse)
def get_pull_request(
    pull_request_id: UUID,
    db: Session = Depends(get_db),
):
    pull_request = db.get(PullRequest, pull_request_id)

    if pull_request is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pull request not found.",
        )

    return pull_request


@router.patch("/{pull_request_id}", response_model=PullRequestResponse)
def update_pull_request(
    pull_request_id: UUID,
    pr_data: PullRequestCreate,
    db: Session = Depends(get_db),
):
    pull_request = db.get(PullRequest, pull_request_id)

    if pull_request is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pull request not found.",
        )

    if pr_data.repository_id != pull_request.repository_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A pull request cannot be moved to another repository.",
        )

    if pr_data.github_pr_id != pull_request.github_pr_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="GitHub pull request ID cannot be changed.",
        )

    for field, value in pr_data.model_dump().items():
        if field not in {"repository_id", "github_pr_id"}:
            setattr(pull_request, field, value)

    db.commit()
    db.refresh(pull_request)

    return pull_request
