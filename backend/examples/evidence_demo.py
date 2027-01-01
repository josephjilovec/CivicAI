"""Run from backend: python -m examples.evidence_demo > synthetic-evidence-report.json

In-memory synthetic example only; does not retrieve external sources or alter
your working database. IDs and recording/review times are assigned at runtime.
"""
import json
import logging
import os
import sys

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["LOG_FILE"] = os.devnull
logging.basicConfig(stream=sys.stderr, level=logging.WARNING)

from fastapi.testclient import TestClient
from main import app


def main() -> None:
    with TestClient(app) as client:
        template = {
            "record_key": "demo-budget-001",
            "source_type": "budget",
            "title": "Synthetic maintenance ledger",
            "source_url": "https://example.invalid/synthetic/ledger",
            "synthetic": True,
        }
        response = client.post("/api/v1/evidence/snapshots", json={
            **template, "retrieved_at": "2026-12-01T15:00:00Z",
            "content": "Maintenance: 100 dollars\nTraining: 50 dollars\n",
        })
        response.raise_for_status()
        first = response.json()
        response = client.post("/api/v1/evidence/snapshots", json={
            **template, "retrieved_at": "2026-12-02T15:00:00Z",
            "content": "Maintenance: 120 dollars\nTraining: 50 dollars\n",
            "expected_previous_snapshot_id": first["snapshot_id"],
        })
        response.raise_for_status()
        second = response.json()
        response = client.post("/api/v1/evidence/reviews", json={
            "snapshot_id": second["snapshot_id"],
            "start_line": 1, "end_line": 1,
            "reviewer_label": "Synthetic example reviewer",
            "disposition": "needs_context",
            "context_note": "The synthetic maintenance value increased by 20 dollars. "
                            "No cause, authorization decision, or misconduct is established.",
        })
        response.raise_for_status()
        report = client.get("/api/v1/evidence/records/demo-budget-001")
        report.raise_for_status()
        diff = client.get("/api/v1/evidence/diff", params={
            "before_id": first["snapshot_id"], "after_id": second["snapshot_id"],
        })
        diff.raise_for_status()
        print(json.dumps({"report": report.json(), "comparison": diff.json()}, indent=2))


if __name__ == "__main__":
    main()
