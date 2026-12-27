"""
Configuration settings for CivicAI backend
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./data/civicai.db"
    )
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Redis (for Celery)
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # Data Storage
    DATA_DIR: str = os.getenv("DATA_DIR", "./data")
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./data/uploads")
    
    # ML Models
    MODEL_CACHE_DIR: str = os.getenv("MODEL_CACHE_DIR", "./models/cache")
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    ENABLE_EMBEDDINGS: bool = False
    USE_GPU: bool = os.getenv("USE_GPU", "false").lower() == "true"
    
    # Vector DB
    VECTOR_DB_PATH: str = os.getenv("VECTOR_DB_PATH", "./data/vector_db")
    VECTOR_DB_TYPE: str = os.getenv("VECTOR_DB_TYPE", "chroma")  # chroma or faiss
    
    # FOIA & Data Sources
    FOIA_API_KEY: Optional[str] = os.getenv("FOIA_API_KEY")
    DOJ_API_KEY: Optional[str] = os.getenv("DOJ_API_KEY")
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "./logs/civicai.log")
    
    # Governance
    IMMUTABLE_LOG_PATH: str = os.getenv("IMMUTABLE_LOG_PATH", "./data/audit_logs")
    OVERSIGHT_COUNCIL_SIZE: int = 7
    AUDIT_ROTATION_DAYS: int = 30
    
    # CORS
    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


settings = Settings()

