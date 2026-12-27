"""
Data models for database tables
"""
from sqlalchemy import Column, String, Integer, DateTime, Text, JSON, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy import Uuid as UUID
from datetime import datetime
import uuid

from core.database import Base


class DataSource(Base):
    """Data source model"""
    __tablename__ = "data_sources"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_type = Column(String(50), nullable=False)  # foia, doj, court, police, budget
    source_url = Column(Text)
    source_id = Column(String(255))
    record_metadata = Column("metadata", JSON)
    status = Column(String(50), default="pending")  # pending, processing, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    documents = relationship("Document", back_populates="data_source")
    analyses = relationship("Analysis", back_populates="data_source")


class Document(Base):
    """Document model for ingested data"""
    __tablename__ = "documents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    data_source_id = Column(UUID(as_uuid=True), ForeignKey("data_sources.id"))
    title = Column(String(500))
    content = Column(Text)
    document_type = Column(String(100))  # report, docket, complaint, etc.
    record_metadata = Column("metadata", JSON)
    extracted_entities = Column(JSON)  # Named entities extracted
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    data_source = relationship("DataSource", back_populates="documents")


class Entity(Base):
    """Entity model for people, agencies, etc."""
    __tablename__ = "entities"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_type = Column(String(50), nullable=False)  # officer, judge, prosecutor, agency, fbi_agent
    name = Column(String(255))
    identifier = Column(String(255))  # Badge number, ID, etc.
    jurisdiction = Column(String(100))
    record_metadata = Column("metadata", JSON)
    integrity_score = Column(Float, default=0.0)
    risk_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    patterns = relationship("Pattern", back_populates="entity")
    anomalies = relationship("Anomaly", back_populates="entity")


class Pattern(Base):
    """Detected pattern model"""
    __tablename__ = "patterns"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_id = Column(UUID(as_uuid=True), ForeignKey("entities.id"))
    pattern_type = Column(String(100))  # repeated_wording, inconsistent_narrative, etc.
    description = Column(Text)
    confidence = Column(Float)
    evidence = Column(JSON)  # Document IDs, quotes, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    entity = relationship("Entity", back_populates="patterns")


class Anomaly(Base):
    """Anomaly detection model"""
    __tablename__ = "anomalies"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_id = Column(UUID(as_uuid=True), ForeignKey("entities.id"), nullable=True)
    anomaly_type = Column(String(100))  # statistical, behavioral, temporal
    category = Column(String(100))  # misconduct, budget, outcome
    description = Column(Text)
    severity = Column(Float)  # 0.0 to 1.0
    evidence = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    entity = relationship("Entity", back_populates="anomalies")


class Analysis(Base):
    """Analysis run model"""
    __tablename__ = "analyses"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    data_source_id = Column(UUID(as_uuid=True), ForeignKey("data_sources.id"))
    analysis_type = Column(String(50))  # pattern, anomaly, statistical, nlp
    status = Column(String(50), default="running")  # running, completed, failed
    results = Column(JSON)
    parameters = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    data_source = relationship("DataSource", back_populates="analyses")

