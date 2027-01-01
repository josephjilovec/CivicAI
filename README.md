# CivicAI

An experimental open-source public-records analysis and transparency toolkit. It can store user-supplied public records, run keyword/pattern, statistical, anomaly and NLP heuristics, and display database-backed dashboard data.

**Results are research leads, not evidence of wrongdoing or reliable measures of an individual's integrity.** No live agency integration, automated FOIA submission, or validated enforcement system is provided.

## Quick start (no external services or API keys)

Install Git, Python 3.12 and Node.js 22 or newer LTS.

```sh
git clone https://github.com/josephjilovec/CivicAI.git
cd CivicAI/backend
python -m venv .venv
```

Activate the virtual environment: PowerShell `.venv\Scripts\Activate.ps1`; macOS/Linux `source .venv/bin/activate`.

```sh
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

SQLite data/civicai.db is initialized automatically in the backend directory. Verify http://localhost:8000/health, then open http://localhost:8000/docs.

In another terminal from the cloned repository:

```sh
cd frontend
npm install
npm run dev
```

Open http://localhost:3000. The dashboard begins empty; it does not invent data when an API fails.

## Analyze a record

In the API docs, expand POST /api/v1/data/ingest, click Try it out, and submit this **synthetic** example:

```json
{
  "source_type": "budget",
  "title": "Synthetic maintenance report",
  "source_id": "example-001",
  "content": "Public maintenance budget: 100 dollars. Maintenance budget: 100 dollars.",
  "metadata": {"synthetic": true, "value": 100}
}
```

Copy the returned ingestion_id. In POST /api/v1/analysis/run, submit:

```json
{
  "data_source_ids": ["PASTE_THE_INGESTION_ID_HERE"],
  "analysis_type": "pattern",
  "parameters": {}
}
```

Replace pattern with nlp, statistical or anomaly to try other supported modes. Results are returned in the response; the dashboard displays existing database records, not automatically generated person-level integrity scores. Store original public-source references in source_url or source_id; remote fetching is disabled by design, so download and review public documents yourself and paste relevant text. Do not submit sensitive personal data. The FOIA endpoint creates a draft only; it does not contact an agency.

## Capture evidence before analysis

The separate local evidence workflow stores user-supplied public-record text as
append-only revisions, hashes the exact content and provenance manifests, provides
a change diff, and records human review notes tied to exact cited lines. It does
not fetch sources, authenticate documents, contact agencies, or infer misconduct.
See [the evidence workflow](docs/EVIDENCE_WORKFLOW.md) for API examples, an
isolated synthetic report, and explicit integrity limitations.

## Test

From backend with the virtual environment activated, run `python -m pytest tests -q`. This uses an isolated in-memory SQLite database and checks ingestion, all four analysis modes, dashboard and validation. From frontend, `npm run build` verifies the production build.

## Optional configuration

Set DATABASE_URL in backend/.env for your own PostgreSQL instance and install the PostgreSQL driver using pip. The optional requirements file also lists sentence-transformers for local cached embeddings (disabled by default); set ENABLE_EMBEDDINGS=true only after installing and obtaining the model locally. These optional configurations are not verified by the SQLite tests. Change the frontend API origin with NEXT_PUBLIC_API_URL in frontend/.env.local.

The application is intended for local exploration. It lacks production authentication, access controls, independently validated scoring, and evidentiary audit guarantees. Do not expose it publicly or use automated flags to make decisions about individuals. Other historical project reports may describe aspirations rather than working features.

MIT license.
