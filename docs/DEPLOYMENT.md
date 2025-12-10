# Deployment Guide

## Prerequisites

- Docker and Docker Compose
- PostgreSQL 14+ (if not using Docker)
- Redis (if not using Docker)
- Python 3.11+
- Node.js 18+

## Quick Start with Docker

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd CivicAI
   ```

2. Create environment file:
   ```bash
   cp backend/.env.example backend/.env
   # Edit .env with your configuration
   ```

3. Start services:
   ```bash
   docker-compose up -d
   ```

4. Initialize database:
   ```bash
   docker-compose exec backend python scripts/init_db.py
   ```

5. Access:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## Manual Deployment

### Backend

1. Install dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. Set up database:
   ```bash
   createdb civicai
   # Run migrations
   ```

3. Configure environment:
   ```bash
   cp .env.example .env
   # Edit .env
   ```

4. Run server:
   ```bash
   uvicorn main:app --reload
   ```

### Frontend

1. Install dependencies:
   ```bash
   cd frontend
   npm install
   ```

2. Configure environment:
   ```bash
   # Set API_URL in next.config.js or .env.local
   ```

3. Run development server:
   ```bash
   npm run dev
   ```

4. Build for production:
   ```bash
   npm run build
   npm start
   ```

## Production Deployment

### Backend (Production)

1. Use a production WSGI server:
   ```bash
   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

2. Set up reverse proxy (Nginx):
   ```nginx
   server {
       listen 80;
       server_name api.civicai.example;

       location / {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

3. Set up SSL with Let's Encrypt

### Frontend (Production)

1. Build:
   ```bash
   npm run build
   ```

2. Serve with Nginx:
   ```nginx
   server {
       listen 80;
       server_name civicai.example;

       root /path/to/frontend/.next;
       index index.html;

       location / {
           try_files $uri $uri/ /index.html;
       }
   }
   ```

## Environment Variables

### Backend

- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `SECRET_KEY`: Secret key for encryption
- `FOIA_API_KEY`: FOIA API key (optional)
- `DOJ_API_KEY`: DOJ API key (optional)

### Frontend

- `API_URL`: Backend API URL
- `NEXT_PUBLIC_API_URL`: Public API URL

## Monitoring

- Set up logging: Configure log rotation
- Set up monitoring: Use tools like Prometheus + Grafana
- Set up alerts: Monitor system health

## Backup

- Database: Regular PostgreSQL backups
- Audit logs: Immutable logs should be backed up separately
- Data files: Backup data directory

## Security Checklist

- [ ] Change default passwords
- [ ] Enable HTTPS
- [ ] Set up firewall rules
- [ ] Configure CORS properly
- [ ] Enable rate limiting
- [ ] Set up authentication
- [ ] Regular security updates
- [ ] Monitor for vulnerabilities

