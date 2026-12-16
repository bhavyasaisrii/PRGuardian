from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import Analysis, Finding
from app.schemas import FindingCreate, FindingResponse


router = APIRouter(
    prefix="/findings",
    tags=["Findings"],
)


@router.post(
    "/",
    response_model=FindingResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_finding(
    finding_data: FindingCreate,
    db: Session = Depends(get_db),
):
    analysis = db.get(Analysis, finding_data.analysis_id)

    if analysis is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found.",
        )

    finding = Finding(**finding_data.model_dump())

    db.add(finding)
    db.commit()
    db.refresh(finding)

    return finding


@router.get(
    "/analysis/{analysis_id}",
    response_model=list[FindingResponse],
)
def list_analysis_findings(
    analysis_id: UUID,
    severity: str | None = None,
    db: Session = Depends(get_db),
):
    analysis = db.get(Analysis, analysis_id)

    if analysis is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found.",
        )

    statement = select(Finding).where(
        Finding.analysis_id == analysis_id
    )

    if severity:
        statement = statement.where(
            Finding.severity == severity.lower()
        )

    statement = statement.order_by(Finding.created_at.desc())

    return db.scalars(statement).all()


@router.get("/{finding_id}", response_model=FindingResponse)
def get_finding(
    finding_id: UUID,
    db: Session = Depends(get_db),
):
    finding = db.get(Finding, finding_id)

    if finding is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Finding not found.",
        )

    return finding


@router.delete(
    "/{finding_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_finding(
    finding_id: UUID,
    db: Session = Depends(get_db),
):
    finding = db.get(Finding, finding_id)

    if finding is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Finding not found.",
        )

    db.delete(finding)
    db.commit()

    return None
