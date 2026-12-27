"""
Database configuration and session management
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.engine import make_url
from pathlib import Path
from sqlalchemy.orm import sessionmaker
from config import settings

# Create database engine
url = make_url(settings.DATABASE_URL)
if url.get_backend_name() == "sqlite":
    if url.database and url.database != ":memory:":
        Path(url.database).parent.mkdir(parents=True, exist_ok=True)
    from sqlalchemy.pool import StaticPool
    kwargs = {"connect_args": {"check_same_thread": False}}
    if url.database == ":memory:":
        kwargs["poolclass"] = StaticPool
else:
    kwargs = {"pool_size": 10, "max_overflow": 20}
engine = create_engine(url, pool_pre_ping=True, **kwargs)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

