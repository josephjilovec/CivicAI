"""
AI Governance models
"""
from sqlalchemy import Column, String, Integer, DateTime, Text, JSON, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy import Uuid as UUID
from datetime import datetime
import uuid

from core.database import Base


class AISystem(Base):
    """Monitored AI system model"""
    __tablename__ = "ai_systems"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    system_name = Column(String(255), nullable=False)  # InstitutionalAI, PrivateAI, etc.
    system_type = Column(String(50))  # institutional, private, transparency, auditor
    description = Column(Text)
    status = Column(String(50), default="active")  # active, suspended, monitoring
    record_metadata = Column("metadata", JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    audit_logs = relationship("AuditLog", back_populates="ai_system")


class AuditLog(Base):
    """Immutable audit log entry"""
    __tablename__ = "audit_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ai_system_id = Column(UUID(as_uuid=True), ForeignKey("ai_systems.id"))
    action_type = Column(String(100))  # decision, query, modification, etc.
    action_description = Column(Text)
    input_data = Column(JSON)
    output_data = Column(JSON)
    hash = Column(String(64), nullable=False)  # Cryptographic hash for immutability
    previous_hash = Column(String(64))  # Chain hash
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    ai_system = relationship("AISystem", back_populates="audit_logs")


class OversightCouncil(Base):
    """Oversight council member model"""
    __tablename__ = "oversight_council"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    member_type = Column(String(50))  # human, ai
    member_name = Column(String(255))
    member_id = Column(String(255))  # For AI systems, reference to AISystem
    role = Column(String(100))  # reviewer, auditor, enforcer
    selected_at = Column(DateTime, default=datetime.utcnow)
    rotation_date = Column(DateTime)  # When this member should be rotated
    is_active = Column(Boolean, default=True)
    record_metadata = Column("metadata", JSON)


class CitizenReport(Base):
    """Citizen report model"""
    __tablename__ = "citizen_reports"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_type = Column(String(100))  # misconduct, anomaly, abuse, etc.
    description = Column(Text, nullable=False)
    entity_type = Column(String(50))
    entity_id = Column(String(255))
    evidence_urls = Column(JSON)
    anonymous = Column(Boolean, default=True)
    reporter_id = Column(String(255), nullable=True)  # Only if not anonymous
    status = Column(String(50), default="pending")  # pending, reviewed, resolved, dismissed
    created_at = Column(DateTime, default=datetime.utcnow)
    reviewed_at = Column(DateTime, nullable=True)
    reviewed_by = Column(String(255), nullable=True)


class FlaggedIncident(Base):
    """Flagged incident requiring review"""
    __tablename__ = "flagged_incidents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    incident_type = Column(String(100))  # abuse, anomaly, pattern, citizen_report
    severity = Column(Float)  # 0.0 to 1.0
    description = Column(Text)
    evidence = Column(JSON)  # Audit log IDs, report IDs, etc.
    status = Column(String(50), default="flagged")  # flagged, under_review, resolved, dismissed
    assigned_to = Column(String(255), nullable=True)  # Council member ID
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    resolution = Column(Text, nullable=True)


class EnforcementAction(Base):
    """Enforcement action taken"""
    __tablename__ = "enforcement_actions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    incident_id = Column(UUID(as_uuid=True), ForeignKey("flagged_incidents.id"))
    action_type = Column(String(100))  # suspend, alert, expose, escalate
    action_description = Column(Text)
    target_system_id = Column(UUID(as_uuid=True), ForeignKey("ai_systems.id"), nullable=True)
    executed_at = Column(DateTime, default=datetime.utcnow)
    executed_by = Column(String(255))  # System or council member
    result = Column(JSON)

