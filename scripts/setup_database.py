"""
Database setup script
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from core.database import engine, Base
from models.data_models import *
from models.governance_models import *
from config import settings

def setup_database():
    """Create all database tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database setup complete!")

if __name__ == "__main__":
    setup_database()

