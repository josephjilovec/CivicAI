# CivicAI Setup Instructions

## Complete Setup Guide

### Prerequisites

1. **Docker & Docker Compose** (Recommended)
   - Download from: https://www.docker.com/products/docker-desktop
   - Verify: `docker --version` and `docker-compose --version`

2. **Manual Setup Requirements:**
   - Python 3.11+
   - Node.js 18+
   - PostgreSQL 14+
   - Redis (optional, for Celery)

### Option 1: Docker Setup (Easiest)

1. **Navigate to project:**
   ```bash
   cd C:\Users\realj\Desktop\CivicAI
   ```

2. **Create environment file:**
   ```bash
   # Copy example (if exists) or create manually
   # Backend .env file should be in backend/.env
   ```

3. **Start all services:**
   ```bash
   docker-compose up -d
   ```

4. **Initialize database:**
   ```bash
   docker-compose exec backend python scripts/setup_database.py
   ```

5. **Add sample data (optional):**
   ```bash
   docker-compose exec backend python scripts/init_sample_data.py
   ```

6. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Option 2: Manual Setup

#### Backend Setup

1. **Navigate to backend:**
   ```bash
   cd C:\Users\realj\Desktop\CivicAI\backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up database:**
   ```bash
   # Create PostgreSQL database
   createdb civicai
   
   # Or using psql:
   psql -U postgres
   CREATE DATABASE civicai;
   ```

5. **Configure environment:**
   ```bash
   # Create .env file in backend/ directory
   # Copy from .env.example or create with:
   DATABASE_URL=postgresql://postgres:postgres@localhost:5432/civicai
   SECRET_KEY=your-secret-key-here
   ```

6. **Initialize database:**
   ```bash
   python scripts/setup_database.py
   ```

7. **Run backend:**
   ```bash
   uvicorn main:app --reload
   ```

#### Frontend Setup

1. **Navigate to frontend:**
   ```bash
   cd C:\Users\realj\Desktop\CivicAI\frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Configure API URL:**
   - Edit `next.config.js` or create `.env.local`:
   ```
   API_URL=http://localhost:8000
   ```

4. **Run frontend:**
   ```bash
   npm run dev
   ```

### Verification Steps

1. **Check backend is running:**
   ```bash
   curl http://localhost:8000/health
   # Should return: {"status": "healthy"}
   ```

2. **Check API documentation:**
   - Visit: http://localhost:8000/docs
   - Should show Swagger UI

3. **Check frontend:**
   - Visit: http://localhost:3000
   - Should show CivicAI dashboard

### Troubleshooting

#### Database Connection Issues

- Ensure PostgreSQL is running
- Check DATABASE_URL in .env file
- Verify database exists: `psql -l | grep civicai`

#### Port Conflicts

- Backend default: 8000
- Frontend default: 3000
- PostgreSQL default: 5432
- Redis default: 6379

Change ports in `docker-compose.yml` if needed.

#### Import Errors

- Ensure all Python packages are installed: `pip install -r requirements.txt`
- Check that all `__init__.py` files exist in package directories
- Verify Python path includes backend directory

#### Frontend Build Issues

- Clear node_modules: `rm -rf node_modules && npm install`
- Check Node.js version: `node --version` (should be 18+)
- Verify all dependencies installed

### Next Steps

1. **Review Documentation:**
   - README.md - Project overview
   - docs/ARCHITECTURE.md - System design
   - docs/API.md - API reference
   - QUICKSTART.md - Quick start guide

2. **Test the System:**
   - Submit test data via API
   - Run analysis
   - Check governance logs
   - Submit citizen report

3. **Customize:**
   - Add your data sources
   - Configure analysis parameters
   - Customize dashboard
   - Set up monitoring

### Production Deployment

See `docs/DEPLOYMENT.md` for production deployment instructions.

---

**Setup Complete!** 🎉

The system is now ready to use. Start by exploring the dashboard at http://localhost:3000

