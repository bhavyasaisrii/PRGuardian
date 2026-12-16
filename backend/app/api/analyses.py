from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import Analysis, PullRequest
from app.schemas import AnalysisCreate, AnalysisResponse


router = APIRouter(
    prefix="/analyses",
    tags=["Analyses"],
)


@router.post(
    "/",
    response_model=AnalysisResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_analysis(
    analysis_data: AnalysisCreate,
    db: Session = Depends(get_db),
):
    pull_request = db.get(PullRequest, analysis_data.pull_request_id)

    if pull_request is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pull request not found.",
        )

    analysis = Analysis(
        pull_request_id=analysis_data.pull_request_id,
        status="pending",
    )

    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    return analysis


@router.get("/", response_model=list[AnalysisResponse])
def list_analyses(
    db: Session = Depends(get_db),
):
    statement = select(Analysis).order_by(Analysis.created_at.desc())
    return db.scalars(statement).all()


@router.get("/{analysis_id}", response_model=AnalysisResponse)
def get_analysis(
    analysis_id: UUID,
    db: Session = Depends(get_db),
):
    analysis = db.get(Analysis, analysis_id)

    if analysis is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found.",
        )

    return analysis


@router.patch("/{analysis_id}/status", response_model=AnalysisResponse)
def update_analysis_status(
    analysis_id: UUID,
    new_status: str,
    db: Session = Depends(get_db),
):
    allowed_statuses = {"pending", "running", "completed", "failed"}

    if new_status not in allowed_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Status must be one of: {', '.join(sorted(allowed_statuses))}.",
        )

    analysis = db.get(Analysis, analysis_id)

    if analysis is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found.",
        )

    analysis.status = new_status

    if new_status == "running" and analysis.started_at is None:
        analysis.started_at = datetime.now(timezone.utc)

    if new_status in {"completed", "failed"}:
        analysis.completed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(analysis)

    return analysis


@router.delete("/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_analysis(
    analysis_id: UUID,
    db: Session = Depends(get_db),
):
    analysis = db.get(Analysis, analysis_id)

    if analysis is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found.",
        )

    db.delete(analysis)
    db.commit()

    return None
