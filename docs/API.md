# CivicAI API Documentation

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

Currently, the API is open. Future versions will implement authentication.

## Endpoints

### Data Ingestion

#### POST `/data/ingest`

Ingest data from a public source.

**Request Body:**
```json
{
  "source_type": "doj",
  "source_url": "https://example.com/report.pdf",
  "source_id": "DOJ-2024-001",
  "metadata": {}
}
```

**Response:**
```json
{
  "ingestion_id": "uuid",
  "status": "queued",
  "message": "Data ingestion queued for processing",
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### GET `/data/sources`

List all data sources.

**Query Parameters:**
- `source_type` (optional): Filter by type
- `limit` (default: 100): Number of results
- `offset` (default: 0): Pagination offset

#### POST `/data/foia/request`

Create a FOIA request.

**Request Body:**
```json
{
  "agency": "FBI",
  "description": "Request for public records"
}
```

### Analysis

#### POST `/analysis/run`

Run analysis on data sources.

**Request Body:**
```json
{
  "data_source_ids": ["uuid1", "uuid2"],
  "analysis_type": "pattern",
  "parameters": {}
}
```

**Response:**
```json
{
  "analysis_id": "uuid",
  "status": "completed",
  "results": {},
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### GET `/analysis/patterns`

Get detected patterns.

**Query Parameters:**
- `entity_type` (optional): Filter by entity type
- `entity_id` (optional): Filter by entity ID
- `limit` (default: 100): Number of results

#### GET `/analysis/anomalies`

Get detected anomalies.

**Query Parameters:**
- `threshold` (default: 0.7): Minimum severity
- `category` (optional): Filter by category
- `limit` (default: 100): Number of results

#### GET `/analysis/integrity-scores`

Get integrity scores for entities.

**Query Parameters:**
- `entity_type`: Required entity type
- `entity_id` (optional): Specific entity ID

### Governance

#### GET `/governance/audit-logs`

Get audit logs from immutable ledger.

**Query Parameters:**
- `ai_system` (optional): Filter by AI system
- `action_type` (optional): Filter by action type
- `start_date` (optional): Start date filter
- `end_date` (optional): End date filter
- `limit` (default: 100): Number of results

#### GET `/governance/ai-systems`

List all monitored AI systems.

#### GET `/governance/oversight-council`

Get current oversight council members.

#### POST `/governance/citizen-report`

Submit a citizen report.

**Request Body:**
```json
{
  "report_type": "misconduct",
  "description": "Description of issue",
  "entity_type": "officer",
  "entity_id": "12345",
  "evidence_urls": [],
  "anonymous": true
}
```

#### GET `/governance/flagged-incidents`

Get flagged incidents requiring review.

**Query Parameters:**
- `status` (optional): Filter by status
- `limit` (default: 100): Number of results

### Dashboard

#### GET `/dashboard/overview`

Get dashboard overview statistics.

**Query Parameters:**
- `jurisdiction` (optional): Filter by jurisdiction
- `time_period` (default: "30d"): Time period

#### GET `/dashboard/trends`

Get trend data.

**Query Parameters:**
- `metric`: Metric to analyze
- `entity_type` (optional): Filter by entity type
- `days` (default: 90): Number of days

#### GET `/dashboard/risk-indicators`

Get risk indicators.

**Query Parameters:**
- `entity_type` (optional): Filter by entity type
- `threshold` (default: 0.7): Minimum risk score
- `limit` (default: 50): Number of results

#### GET `/dashboard/integrity-map`

Get integrity scores mapped by jurisdiction.

**Query Parameters:**
- `jurisdiction` (optional): Filter by jurisdiction

#### GET `/dashboard/recent-activity`

Get recent system activity.

**Query Parameters:**
- `limit` (default: 20): Number of results

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message"
}
```

**Status Codes:**
- `200`: Success
- `400`: Bad Request
- `404`: Not Found
- `500`: Internal Server Error

