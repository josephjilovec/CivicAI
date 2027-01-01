"""Deterministic fixtures for capture, versioning, review, and tamper detection."""
import os
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

import hashlib
import json
from uuid import UUID
from fastapi.testclient import TestClient

from core.database import SessionLocal
from main import app
from models.data_models import Document
from models.evidence_models import EvidenceReview, EvidenceSnapshot


def snapshot_payload(record_key, content="Maintenance: $100\nReport: synthetic\n", **changes):
    return {
        "record_key": record_key, "source_type": "budget", "title": "Synthetic ledger",
        "source_url": "https://example.invalid/public/ledger",
        "retrieved_at": "2026-12-01T08:00:00-07:00", "content": content,
        "synthetic": True, **changes,
    }


def post_snapshot(client, record_key, content="Maintenance: $100\nReport: synthetic\n", **changes):
    result = client.post("/api/v1/evidence/snapshots", json=snapshot_payload(record_key, content, **changes))
    assert result.status_code == 201, result.text
    return result.json()


def check_manifest(payload, digest_field, omit):
    expected = {key: value for key, value in payload.items() if key not in {*omit, digest_field}}
    encoded = json.dumps(expected, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    assert hashlib.sha256(encoded).hexdigest() == payload[digest_field]


def test_capture_compare_review_and_analysis():
    with TestClient(app) as client:
        text = "Maintenance: $100\nReport: synthetic\n"
        first = post_snapshot(client, "fixture-chain", text)
        assert first["revision"] == 1
        assert first["previous_snapshot_id"] is None
        assert first["retrieved_at"] == "2026-12-01T15:00:00.000000+00:00"
        assert first["content_sha256"] == hashlib.sha256(text.encode()).hexdigest()
        check_manifest(first, "manifest_sha256", {"qualification"})
        retrieved = client.get("/api/v1/evidence/snapshots/" + first["snapshot_id"]).json()
        assert retrieved["content"] == text

        second = post_snapshot(client, "fixture-chain", "Maintenance: $120\nReport: synthetic\n",
                               expected_previous_snapshot_id=first["snapshot_id"],
                               retrieved_at="2026-12-02T15:00:00Z")
        assert second["revision"] == 2
        assert second["previous_snapshot_id"] == first["snapshot_id"]
        assert second["previous_manifest_sha256"] == first["manifest_sha256"]
        diff = client.get("/api/v1/evidence/diff", params={"before_id": first["snapshot_id"],
                                                          "after_id": second["snapshot_id"]}).json()
        assert diff["content_changed"]
        assert "-Maintenance: $100" in diff["unified_diff"]
        assert "+Maintenance: $120" in diff["unified_diff"]
        assert client.get("/api/v1/evidence/snapshots/" + first["snapshot_id"]).json()["content"] == text

        review_result = client.post("/api/v1/evidence/reviews", json={
            "snapshot_id": second["snapshot_id"], "start_line": 1, "end_line": 1,
            "reviewer_label": "Synthetic reviewer", "disposition": "checked_in_context",
            "context_note": "Synthetic value changed; reason for the change is not established.",
        })
        assert review_result.status_code == 201, review_result.text
        review = review_result.json()
        assert review["excerpt"] == "Maintenance: $120\n"
        check_manifest(review, "review_sha256", {"qualification"})
        report = client.get("/api/v1/evidence/records/fixture-chain").json()
        assert report["integrity"] == "local_hash_chain_verified"
        assert report["automated_conclusions"] == []
        assert len(report["snapshots"]) == 2
        assert report["reviewed_excerpts"][0]["source_url"] == second["source_url"]
        assert report["reviewed_excerpts"][0]["content_sha256"] == second["content_sha256"]
        assert report["reviewed_excerpts"][0]["interpretation_status"] == "human_review_note_unverified"
        assert "not proof of misconduct" in report["qualification"]
        analysis = client.post("/api/v1/analysis/run", json={
            "data_source_ids": [second["data_source_id"]], "analysis_type": "pattern",
        })
        assert analysis.status_code == 200
        assert analysis.json()["status"] == "completed"


def test_conflicts_validation_and_no_cross_record_diff():
    with TestClient(app) as client:
        root = post_snapshot(client, "fixture-conflict")
        status = client.post("/api/v1/evidence/snapshots", json=snapshot_payload("fixture-conflict"))
        assert status.status_code == 409
        for changes in [
            {"retrieved_at": "2026-12-02T15:00:00"},
            {"source_url": "file:///tmp/secret"},
            {"source_url": "https://user:password@example.invalid/"},
            {"content": "   "},
        ]:
            assert client.post("/api/v1/evidence/snapshots", json=snapshot_payload(
                "fixture-invalid", **changes
            )).status_code == 422
        assert client.post("/api/v1/evidence/snapshots", json=snapshot_payload(
            "fixture-conflict", expected_previous_snapshot_id=root["snapshot_id"],
            retrieved_at="2026-11-30T15:00:00Z"
        )).status_code == 422
        assert client.post("/api/v1/evidence/snapshots", json=snapshot_payload(
            "fixture-conflict", expected_previous_snapshot_id=root["snapshot_id"], synthetic=False
        )).status_code == 422
        other = post_snapshot(client, "fixture-other")
        assert client.get("/api/v1/evidence/diff", params={"before_id": root["snapshot_id"],
                                                          "after_id": other["snapshot_id"]}).status_code == 422
        assert client.get("/api/v1/evidence/records/fixture-missing").status_code == 404
        assert client.post("/api/v1/evidence/reviews", json={
            "snapshot_id": root["snapshot_id"], "start_line": 1, "end_line": 999,
            "reviewer_label": "Reviewer", "disposition": "needs_context", "context_note": "Check",
        }).status_code == 422
        assert len(client.get("/api/v1/evidence/records/fixture-conflict").json()["snapshots"]) == 1


def test_exact_content_hash_and_tampered_record_are_not_trusted():
    with TestClient(app) as client:
        first = post_snapshot(client, "fixture-tamper", "One\r\nTwo\r\n")
        second = post_snapshot(client, "fixture-tamper", "One\nTwo\n",
                               expected_previous_snapshot_id=first["snapshot_id"])
        diff = client.get("/api/v1/evidence/diff", params={"before_id": first["snapshot_id"],
                                                          "after_id": second["snapshot_id"]}).json()
        assert diff["content_changed"] and diff["unified_diff"] == ""
        with SessionLocal() as db:
            record = db.get(Document, UUID(first["document_id"]))
            record.content = "Tampered"
            db.commit()
        assert client.get("/api/v1/evidence/records/fixture-tamper").status_code == 409
        assert client.get("/api/v1/evidence/snapshots/" + second["snapshot_id"]).status_code == 409
        assert client.post("/api/v1/evidence/snapshots", json=snapshot_payload(
            "fixture-tamper", expected_previous_snapshot_id=second["snapshot_id"]
        )).status_code == 409


def test_tampered_manifest_and_review_are_detected():
    with TestClient(app) as client:
        snapshot = post_snapshot(client, "fixture-review-tamper")
        review = client.post("/api/v1/evidence/reviews", json={
            "snapshot_id": snapshot["snapshot_id"], "start_line": 1, "end_line": 1,
            "reviewer_label": "Reviewer", "disposition": "needs_context", "context_note": "Check",
        }).json()
        with SessionLocal() as db:
            db.get(EvidenceReview, UUID(review["review_id"])).context_note = "Tampered"
            db.commit()
        assert client.get("/api/v1/evidence/records/fixture-review-tamper").status_code == 409
        snapshot = post_snapshot(client, "fixture-manifest-tamper")
        with SessionLocal() as db:
            db.get(EvidenceSnapshot, UUID(snapshot["snapshot_id"])).source_url = "https://example.invalid/changed"
            db.commit()
        assert client.get("/api/v1/evidence/records/fixture-manifest-tamper").status_code == 409
