import os
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
from fastapi.testclient import TestClient
from main import app

def test_ingest_analyze_and_dashboard():
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        response = client.post("/api/v1/data/ingest", json={
            "source_type": "budget", "title": "Synthetic example", "content": "The public budget report lists maintenance spending. The public budget report lists maintenance spending.",
            "source_url": "http://127.0.0.1:1/not-fetched", "metadata": {"synthetic": True, "value": 100}
        })
        assert response.status_code == 200, response.text
        source = response.json()
        assert source["status"] == "completed"
        sid = source["ingestion_id"]
        assert client.get(f"/api/v1/data/sources/{sid}").json()["metadata"]["synthetic"]
        for mode in ["pattern", "anomaly", "statistical", "nlp"]:
            res = client.post("/api/v1/analysis/run", json={"data_source_ids": [sid], "analysis_type": mode})
            assert res.status_code == 200, res.text
            assert res.json()["status"] == "completed", res.text
            assert "qualification" in res.json()["results"]
        assert client.get("/api/v1/dashboard/overview").status_code == 200

def test_validation_and_foia_draft():
    with TestClient(app) as client:
        assert client.post("/api/v1/data/ingest", json={"source_type": "budget"}).status_code == 422
        assert client.post("/api/v1/analysis/run", json={"data_source_ids": ["bad"], "analysis_type": "pattern"}).status_code == 422
        assert client.post("/api/v1/analysis/run", json={"data_source_ids": ["00000000-0000-0000-0000-000000000000"], "analysis_type": "pattern"}).status_code == 404
        res = client.post("/api/v1/data/foia/request", params={"agency":"Example", "description":"Example records"})
        assert res.json()["status"] == "draft_not_submitted"
        assert res.json()["submitted_at"] is None

def test_citizen_report_does_not_trigger_enforcement():
    with TestClient(app) as client:
        response = client.post("/api/v1/governance/citizen-report", json={"report_type":"misconduct","description":"Synthetic training report", "entity_id":"synthetic", "evidence_urls":["https://example.invalid"]})
        assert response.status_code == 200, response.text
        assert response.json()["status"] == "pending"
        assert client.get("/api/v1/governance/flagged-incidents").json() == []
        assert client.post("/api/v1/governance/enforcement/trigger", params={"incident_id":"test", "action":"suspend"}).status_code == 501
