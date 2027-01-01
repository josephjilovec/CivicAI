"""Additive local evidence tables; legacy sources remain unchanged."""
from sqlalchemy import Column, ForeignKey, Integer, String, Text, Boolean, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy import Uuid
import uuid

from core.database import Base


class EvidenceSnapshot(Base):
    __tablename__ = "evidence_snapshots"
    __table_args__ = (UniqueConstraint("record_key", "revision", name="uq_evidence_revision"),)

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    record_key = Column(String(200), nullable=False, index=True)
    revision = Column(Integer, nullable=False)
    previous_id = Column(Uuid(as_uuid=True), ForeignKey("evidence_snapshots.id"), nullable=True)
    previous_digest = Column(String(64), nullable=True)
    document_id = Column(Uuid(as_uuid=True), ForeignKey("documents.id"), nullable=False, unique=True)
    source_url = Column(Text, nullable=False)
    source_type = Column(String(50), nullable=False)
    title = Column(String(500), nullable=False)
    # Canonical UTC strings survive SQLite's timezone-naive DateTime storage.
    retrieved_at = Column(String(40), nullable=False)
    recorded_at = Column(String(40), nullable=False)
    synthetic = Column(Boolean, nullable=False)
    content_sha256 = Column(String(64), nullable=False)
    manifest_sha256 = Column(String(64), nullable=False)
    document = relationship("Document")


class EvidenceReview(Base):
    __tablename__ = "evidence_reviews"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    snapshot_id = Column(Uuid(as_uuid=True), ForeignKey("evidence_snapshots.id"), nullable=False, index=True)
    start_line = Column(Integer, nullable=False)
    end_line = Column(Integer, nullable=False)
    excerpt = Column(Text, nullable=False)
    snapshot_digest = Column(String(64), nullable=False)
    reviewer_label = Column(String(100), nullable=False)
    disposition = Column(String(30), nullable=False)
    context_note = Column(Text, nullable=False)
    reviewed_at = Column(String(40), nullable=False)
    review_sha256 = Column(String(64), nullable=False)
