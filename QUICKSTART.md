# Quick Start Guide

Get CivicAI up and running in minutes!

## Prerequisites

- Docker and Docker Compose installed
- Git (optional)

## Installation

### Option 1: Docker (Recommended)

```bash
# Clone or navigate to project
cd CivicAI

# Start all services
docker-compose up -d

# Initialize database
docker-compose exec backend python scripts/setup_database.py

# (Optional) Add sample data
docker-compose exec backend python scripts/init_sample_data.py
```

### Option 2: Manual Setup

#### Backend

```bash
cd backend
pip install -r requirements.txt

# Set up database
createdb civicai
python scripts/setup_database.py

# Run server
uvicorn main:app --reload
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Access

- **Frontend Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## First Steps

1. **View Dashboard**: Navigate to http://localhost:3000
2. **Submit Data**: Use the API to ingest public data
3. **Run Analysis**: Trigger analysis on ingested data
4. **View Governance**: Check the governance page for AI system monitoring

## Example API Calls

### Ingest Data

```bash
curl -X POST http://localhost:8000/api/v1/data/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "source_type": "doj",
    "source_url": "https://example.com/report.pdf"
  }'
```

### Run Analysis

```bash
curl -X POST http://localhost:8000/api/v1/analysis/run \
  -H "Content-Type: application/json" \
  -d '{
    "data_source_ids": ["uuid"],
    "analysis_type": "pattern"
  }'
```

### Submit Citizen Report

```bash
curl -X POST http://localhost:8000/api/v1/governance/citizen-report \
  -H "Content-Type: application/json" \
  -d '{
    "report_type": "misconduct",
    "description": "Description here",
    "anonymous": true
  }'
```

## Troubleshooting

### Database Connection Issues

- Ensure PostgreSQL is running
- Check `DATABASE_URL` in `.env`
- Verify database exists: `createdb civicai`

### Port Conflicts

- Change ports in `docker-compose.yml` if needed
- Backend: 8000
- Frontend: 3000
- PostgreSQL: 5432
- Redis: 6379

### Frontend Can't Connect to Backend

- Check `API_URL` in frontend config
- Ensure backend is running
- Check CORS settings

## Next Steps

- Read [ARCHITECTURE.md](docs/ARCHITECTURE.md) for system design
- Check [API.md](docs/API.md) for API documentation
- See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for production setup

## Support

- Open an issue on GitHub
- Check documentation in `docs/` folder
- Review code comments for implementation details

