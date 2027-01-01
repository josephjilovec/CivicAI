"""Offline provenance for user-supplied, authorized public record text."""
from datetime import datetime, timezone
from difflib import unified_diff
from hashlib import sha256
import json
from uuid import UUID, uuid4

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models.data_models import DataSource, Document
from models.evidence_models import EvidenceSnapshot, EvidenceReview

QUALIFICATION = (
    "Local, user-supplied text and source references; not independently retrieved or authenticated. "
    "A difference or reviewed quotation is a research lead, not proof of misconduct. "
    "Reviewer identity and interpretations are self-attested."
)


class EvidenceError(Exception):
    def __init__(self, status: int, message: str):
        self.status = status
        super().__init__(message)


def utc_string(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="microseconds")


def now_utc() -> str:
    return utc_string(datetime.now(timezone.utc))


def content_digest(text: str) -> str:
    return sha256(text.encode("utf-8")).hexdigest()


def canonical_digest(payload: dict) -> str:
    return content_digest(json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


def snapshot_manifest(snapshot: EvidenceSnapshot) -> dict:
    """Canonical payload for independent integrity verification (schema version 1)."""
    return {
        "schema_version": 1,
        "snapshot_id": str(snapshot.id),
        "record_key": snapshot.record_key,
        "revision": snapshot.revision,
        "previous_snapshot_id": str(snapshot.previous_id) if snapshot.previous_id else None,
        "previous_manifest_sha256": snapshot.previous_digest,
        "document_id": str(snapshot.document_id),
        "data_source_id": str(snapshot.document.data_source_id),
        "source_url": snapshot.source_url,
        "source_type": snapshot.source_type,
        "title": snapshot.title,
        "retrieved_at": snapshot.retrieved_at,
        "recorded_at": snapshot.recorded_at,
        "synthetic": snapshot.synthetic,
        "content_sha256": snapshot.content_sha256,
    }


def review_manifest(review: EvidenceReview) -> dict:
    return {
        "schema_version": 1,
        "review_id": str(review.id),
        "snapshot_id": str(review.snapshot_id),
        "snapshot_manifest_sha256": review.snapshot_digest,
        "start_line": review.start_line,
        "end_line": review.end_line,
        "excerpt": review.excerpt,
        "reviewer_label": review.reviewer_label,
        "disposition": review.disposition,
        "context_note": review.context_note,
        "reviewed_at": review.reviewed_at,
    }


def serialize_snapshot(snapshot: EvidenceSnapshot, include_text: bool = False) -> dict:
    result = {**snapshot_manifest(snapshot), "manifest_sha256": snapshot.manifest_sha256}
    if include_text:
        result["content"] = snapshot.document.content
    return result


def serialize_review(review: EvidenceReview) -> dict:
    return {**review_manifest(review), "review_sha256": review.review_sha256}


class EvidenceService:
    def __init__(self, db: Session):
        self.db = db

    def _get_record(self, record_key: str) -> list[EvidenceSnapshot]:
        return self.db.query(EvidenceSnapshot).filter_by(record_key=record_key).order_by(
            EvidenceSnapshot.revision
        ).all()

    def _snapshot(self, snapshot_id: UUID) -> EvidenceSnapshot:
        item = self.db.get(EvidenceSnapshot, snapshot_id)
        if item is None:
            raise EvidenceError(404, "Snapshot not found")
        return item

    def _verify_chain(self, revisions: list[EvidenceSnapshot]) -> None:
        prior = None
        for index, item in enumerate(revisions, 1):
            if (
                item.revision != index
                or item.previous_id != (prior.id if prior else None)
                or item.previous_digest != (prior.manifest_sha256 if prior else None)
                or item.document is None
                or item.document.content is None
                or content_digest(item.document.content) != item.content_sha256
                or canonical_digest(snapshot_manifest(item)) != item.manifest_sha256
            ):
                raise EvidenceError(409, "Local evidence integrity check failed; do not rely on this record")
            prior = item

    def append(self, *, record_key: str, source_type: str, title: str, source_url: str,
               retrieved_at: datetime, content: str, synthetic: bool,
               expected_previous_snapshot_id: UUID | None) -> dict:
        if not content.strip():
            raise EvidenceError(422, "Content must not be blank")
        revisions = self._get_record(record_key)
        self._verify_chain(revisions)
        previous = revisions[-1] if revisions else None
        if expected_previous_snapshot_id != (previous.id if previous else None):
            raise EvidenceError(409, "Expected previous snapshot is not the current revision")
        captured = utc_string(retrieved_at)
        if previous and captured < previous.retrieved_at:
            raise EvidenceError(422, "Retrieval time cannot precede the previous revision")
        if previous and synthetic != previous.synthetic:
            raise EvidenceError(422, "Synthetic and real-source revisions cannot share a record key")
        source = DataSource(
            source_type=source_type, source_url=source_url, source_id=record_key,
            record_metadata={"evidence_record_key": record_key, "synthetic": synthetic},
            status="completed",
        )
        try:
            self.db.add(source)
            self.db.flush()
            document = Document(
                data_source_id=source.id, title=title, content=content,
                document_type=source_type, record_metadata={"synthetic": synthetic},
            )
            self.db.add(document)
            self.db.flush()
            snapshot = EvidenceSnapshot(
                id=uuid4(), record_key=record_key, revision=len(revisions) + 1,
                previous_id=previous.id if previous else None,
                previous_digest=previous.manifest_sha256 if previous else None,
                document_id=document.id, document=document,
                source_url=source_url, source_type=source_type, title=title,
                retrieved_at=captured, recorded_at=now_utc(), synthetic=synthetic,
                content_sha256=content_digest(content),
            )
            snapshot.manifest_sha256 = canonical_digest(snapshot_manifest(snapshot))
            self.db.add(snapshot)
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            # Concurrent writers cannot create two versions with the same index.
            raise EvidenceError(409, "Concurrent revision conflict; reload the current revision") from exc
        except Exception:
            self.db.rollback()
            raise
        return {**serialize_snapshot(snapshot), "qualification": QUALIFICATION}

    def get_snapshot(self, snapshot_id: UUID) -> dict:
        item = self._snapshot(snapshot_id)
        self._verify_chain(self._get_record(item.record_key))
        return {**serialize_snapshot(item, include_text=True), "qualification": QUALIFICATION}

    def compare(self, before_id: UUID, after_id: UUID) -> dict:
        before, after = self._snapshot(before_id), self._snapshot(after_id)
        if before.record_key != after.record_key or before.revision >= after.revision:
            raise EvidenceError(422, "Compare earlier and later revisions of the same record")
        self._verify_chain(self._get_record(before.record_key))
        # Diff is line-oriented; byte-level differences (e.g. line endings)
        # are represented by the content hashes even when the line diff is empty.
        lines = unified_diff(
            before.document.content.splitlines(), after.document.content.splitlines(),
            fromfile=f"{before.record_key}@{before.revision}",
            tofile=f"{after.record_key}@{after.revision}", lineterm="",
        )
        return {
            "before": serialize_snapshot(before), "after": serialize_snapshot(after),
            "content_changed": before.content_sha256 != after.content_sha256,
            "unified_diff": "\n".join(lines),
            "qualification": QUALIFICATION,
        }

    def review(self, *, snapshot_id: UUID, start_line: int, end_line: int,
               reviewer_label: str, disposition: str, context_note: str) -> dict:
        item = self._snapshot(snapshot_id)
        self._verify_chain(self._get_record(item.record_key))
        lines = item.document.content.splitlines(keepends=True)
        if not 1 <= start_line <= end_line <= len(lines) or end_line - start_line >= 50:
            raise EvidenceError(422, "Select a valid range of at most 50 lines")
        if not reviewer_label.strip() or not context_note.strip():
            raise EvidenceError(422, "Reviewer label and context note are required")
        excerpt = "".join(lines[start_line - 1:end_line])
        if len(excerpt) > 10000:
            raise EvidenceError(422, "Select an excerpt of at most 10000 characters")
        review = EvidenceReview(
            id=uuid4(), snapshot_id=item.id, start_line=start_line, end_line=end_line,
            excerpt=excerpt, snapshot_digest=item.manifest_sha256,
            reviewer_label=reviewer_label, disposition=disposition, context_note=context_note,
            reviewed_at=now_utc(),
        )
        review.review_sha256 = canonical_digest(review_manifest(review))
        self.db.add(review)
        self.db.commit()
        return {**serialize_review(review), "qualification": QUALIFICATION}

    def report(self, record_key: str) -> dict:
        revisions = self._get_record(record_key)
        if not revisions:
            raise EvidenceError(404, "Evidence record not found")
        self._verify_chain(revisions)
        reviews = self.db.query(EvidenceReview).filter(
            EvidenceReview.snapshot_id.in_([s.id for s in revisions])
        ).order_by(EvidenceReview.reviewed_at, EvidenceReview.id).all()
        snapshot_map = {s.id: s for s in revisions}
        findings = []
        for review in reviews:
            snapshot = snapshot_map[review.snapshot_id]
            lines = snapshot.document.content.splitlines(keepends=True)
            if (
                not 1 <= review.start_line <= review.end_line <= len(lines)
                or review.snapshot_digest != snapshot.manifest_sha256
                or review.excerpt != "".join(lines[review.start_line - 1:review.end_line])
                or review.review_sha256 != canonical_digest(review_manifest(review))
            ):
                raise EvidenceError(409, "Local review integrity check failed; do not rely on this report")
            findings.append({
                **serialize_review(review),
                "source_url": snapshot.source_url,
                "retrieved_at": snapshot.retrieved_at,
                "revision": snapshot.revision,
                "content_sha256": snapshot.content_sha256,
                "interpretation_status": "human_review_note_unverified",
            })
        return {
            "record_key": record_key,
            "qualification": QUALIFICATION,
            "integrity": "local_hash_chain_verified",
            "snapshots": [serialize_snapshot(s) for s in revisions],
            "reviewed_excerpts": findings,
            "automated_conclusions": [],
        }
