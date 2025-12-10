# CivicAI — An Open-Source AI Transparency System for Public Oversight

## Mission

CivicAI is an independent, open-source transparency engine built for civilians, journalists, researchers, and advocacy groups. It analyzes public data to identify patterns, anomalies, and systemic risks in law-enforcement behavior, prosecutorial outcomes, public budgets, complaint trends, and judicial record patterns.

## Core Principles

### Integrity-First System
All analysis must be factual, explainable, and grounded in data.

### Allowed Data Sources
- FOIA-released datasets
- DOJ reports and investigations
- Public court datasets and dockets
- Public police department reports
- Budget data and annual audits
- Complaint statistics
- Publicly available arrest data
- Academic research papers
- News archives
- Policy reports
- Body camera footage (when publicly available)
- Public disciplinary logs
- Internal affairs records (when released)

### Open-Source & Civilian-Controlled
This system exists as civic infrastructure, fully transparent and auditable.

### Autonomous Operation
The system operates independently, continuously ingesting data, analyzing patterns, and generating reports.

## System Architecture

### 1. Public Record Intake System
Automatically ingests and processes:
- DOJ investigations
- Public court datasets
- Police department reports
- Budget data
- Annual audits
- Complaint statistics
- Research papers

### 2. NLP + Pattern Detection Engine
Uses advanced NLP to:
- Detect repeated wording in reports
- Find systemic mismatches
- Identify inconsistent narratives
- Extract common misconduct patterns
- Perform anomaly detection in statistical trends

### 3. Statistical Integrity System
Evaluates:
- Disparities in outcomes
- Anomaly trends
- Time-series spikes
- Budget misuse patterns
- Complaint outcome patterns
- Dismissal vs conviction ratios
- Data discrepancies across jurisdictions

### 4. Transparency Dashboard
Web application showing:
- Misconduct risk indicators
- Trend lines
- Integrity scores
- Anomaly flags
- Statistical breakdowns
- Documentation & methodology

### 5. Recursive AI Governance System
Multi-layered oversight architecture:
- **InstitutionalAI**: Monitors institutional AI systems
- **PrivateAI**: Monitors private AI systems
- **TransparencyAI**: Logs all AI actions in immutable ledger
- **AuditorAI**: Monitors TransparencyAI for integrity
- **CitizenInterface**: Dashboard for citizen oversight
- **OversightCouncil**: Rotating human + AI oversight group
- **EnforcementMechanism**: Automated actions for detected abuse

### 6. Audit Log & Reporting Engine
Automatically generates:
- Weekly reports
- Systemic-risk summaries
- Explanations for flags
- Public-data citations

## Tech Stack

### Backend
- Python 3.11+
- FastAPI
- Pandas / Polars
- Scikit-learn & anomaly detection libraries
- HuggingFace transformers (local models)
- PostgreSQL
- Vector DB (Chroma/FAISS)

### Frontend
- Next.js 14+
- React
- Tailwind CSS
- TypeScript

### Infrastructure
- Docker containers
- Automatic ingestion cron jobs
- Local inference for privacy

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 14+
- Docker (optional)

### Installation

```bash
# Clone the repository
cd CivicAI

# Backend setup
cd backend
pip install -r requirements.txt

# Frontend setup
cd ../frontend
npm install

# Database setup
cd ../scripts
python setup_database.py

# Run backend
cd ../backend
uvicorn main:app --reload

# Run frontend (in separate terminal)
cd frontend
npm run dev
```

## Project Structure

```
CivicAI/
├── backend/              # FastAPI backend
│   ├── api/             # API routes
│   ├── core/            # Core business logic
│   ├── models/          # Data models
│   ├── services/        # Service layer
│   ├── ai_governance/   # Recursive AI governance system
│   └── data_ingestion/  # Data intake pipelines
├── frontend/            # Next.js frontend
│   ├── app/             # Next.js app directory
│   ├── components/      # React components
│   └── lib/             # Utilities
├── data/                # Data storage
├── models/              # ML models
├── docs/                # Documentation
├── scripts/             # Utility scripts
└── tests/               # Test suite
```

## Features

### Data Ingestion
- Automated FOIA request generation
- Public dataset scraping
- Report parsing and normalization
- Data validation and cleaning

### Analysis
- NLP-based pattern detection
- Statistical anomaly detection
- Time-series analysis
- Comparative analysis across jurisdictions

### Governance
- Immutable audit logging
- Recursive oversight mechanisms
- Citizen reporting interface
- Automated enforcement rules

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

This project is licensed under the MIT License - see [LICENSE](LICENSE) for details.

## Disclaimer

CivicAI is designed for legal, ethical analysis of publicly available data. All analysis is based on factual, verifiable sources. The system does not engage in surveillance, harassment, or any illegal activities.

## Contact

For questions or concerns, please open an issue on GitHub.

