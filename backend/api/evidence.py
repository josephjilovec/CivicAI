"""Local evidence capture and human-review endpoints (no network retrieval)."""
from datetime import datetime
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import AnyHttpUrl, BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from core.database import get_db
from services.evidence import EvidenceError, EvidenceService

router = APIRouter()


class SnapshotRequest(BaseModel):
    record_key: str = Field(min_length=1, max_length=200, pattern=r"^[A-Za-z0-9][A-Za-z0-9._:-]*$")
    source_type: str = Field(min_length=1, max_length=50)
    title: str = Field(min_length=1, max_length=500)
    source_url: AnyHttpUrl
    retrieved_at: datetime
    content: str = Field(min_length=1, max_length=200000)
    synthetic: bool
    expected_previous_snapshot_id: UUID | None = None

    @field_validator("retrieved_at")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.utcoffset() is None:
            raise ValueError("Provide a timezone-aware retrieval time")
        return value

    @field_validator("source_url")
    @classmethod
    def no_credentials(cls, value: AnyHttpUrl) -> AnyHttpUrl:
        if value.username or value.password:
            raise ValueError("Do not include credentials in a source URL")
        return value


class ReviewRequest(BaseModel):
    snapshot_id: UUID
    start_line: int = Field(ge=1)
    end_line: int = Field(ge=1)
    reviewer_label: str = Field(min_length=1, max_length=100)
    disposition: Literal["checked_in_context", "needs_context", "not_relevant"]
    context_note: str = Field(min_length=1, max_length=2000)


def execute(operation, **kwargs):
    try:
        return operation(**kwargs)
    except EvidenceError as exc:
        raise HTTPException(status_code=exc.status, detail=str(exc)) from exc


@router.post("/snapshots", status_code=201)
def create_snapshot(request: SnapshotRequest, db: Session = Depends(get_db)):
    """Store a user-provided text snapshot, linked to its explicit predecessor."""
    params = request.model_dump()
    params["source_url"] = str(request.source_url)
    return execute(EvidenceService(db).append, **params)


@router.get("/snapshots/{snapshot_id}")
def get_snapshot(snapshot_id: UUID, db: Session = Depends(get_db)):
    """Retrieve exact stored text and its locally verified provenance manifest."""
    return execute(EvidenceService(db).get_snapshot, snapshot_id=snapshot_id)


@router.get("/diff")
def get_diff(before_id: UUID, after_id: UUID, db: Session = Depends(get_db)):
    """Compare two captured revisions without inferring misconduct."""
    return execute(EvidenceService(db).compare, before_id=before_id, after_id=after_id)


@router.post("/reviews", status_code=201)
def create_review(request: ReviewRequest, db: Session = Depends(get_db)):
    """Record a human's context note tied to an exact source excerpt."""
    return execute(EvidenceService(db).review, **request.model_dump())


@router.get("/records/{record_key}")
def get_report(record_key: str, db: Session = Depends(get_db)):
    """Export a verified local chain and source-cited, self-attested review notes."""
    return execute(EvidenceService(db).report, record_key=record_key)
