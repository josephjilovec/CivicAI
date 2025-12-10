"""
Initialize sample data for testing
"""
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from core.database import SessionLocal
from models.data_models import DataSource, Entity
from models.governance_models import AISystem

def init_sample_data():
    """Initialize sample data"""
    db = SessionLocal()
    
    try:
        # Create sample AI systems
        systems = [
            AISystem(
                system_name="InstitutionalAI",
                system_type="institutional",
                description="Sample institutional AI system",
                status="active"
            ),
            AISystem(
                system_name="PrivateAI",
                system_type="private",
                description="Sample private AI system",
                status="active"
            ),
            AISystem(
                system_name="TransparencyAI",
                system_type="transparency",
                description="Monitors all AI systems",
                status="active"
            ),
            AISystem(
                system_name="AuditorAI",
                system_type="auditor",
                description="Monitors TransparencyAI",
                status="active"
            ),
        ]
        
        for system in systems:
            existing = db.query(AISystem).filter(
                AISystem.system_name == system.system_name
            ).first()
            if not existing:
                db.add(system)
        
        # Create sample entities
        entities = [
            Entity(
                entity_type="officer",
                name="Sample Officer",
                identifier="12345",
                jurisdiction="Sample City",
                integrity_score=0.75,
                risk_score=0.3
            ),
            Entity(
                entity_type="judge",
                name="Sample Judge",
                identifier="J001",
                jurisdiction="Sample County",
                integrity_score=0.85,
                risk_score=0.2
            ),
        ]
        
        for entity in entities:
            existing = db.query(Entity).filter(
                Entity.identifier == entity.identifier
            ).first()
            if not existing:
                db.add(entity)
        
        db.commit()
        print("Sample data initialized!")
        
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_sample_data()

