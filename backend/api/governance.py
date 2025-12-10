"""
AI Governance and oversight endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from core.database import get_db
from services.governance import GovernanceService

router = APIRouter()


class AuditLogQuery(BaseModel):
    """Query model for audit logs"""
    ai_system: Optional[str] = None
    action_type: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    limit: int = 100


class CitizenReport(BaseModel):
    """Model for citizen reports"""
    report_type: str
    description: str
    entity_type: Optional[str] = None
    entity_id: Optional[str] = None
    evidence_urls: Optional[List[str]] = None
    anonymous: bool = True


@router.get("/audit-logs")
async def get_audit_logs(
    query: AuditLogQuery = Depends(),
    db: Session = Depends(get_db)
):
    """Get audit logs from immutable ledger"""
    service = GovernanceService(db)
    logs = await service.get_audit_logs(
        ai_system=query.ai_system,
        action_type=query.action_type,
        start_date=query.start_date,
        end_date=query.end_date,
        limit=query.limit
    )
    return logs


@router.get("/ai-systems")
async def list_ai_systems(db: Session = Depends(get_db)):
    """List all monitored AI systems"""
    service = GovernanceService(db)
    systems = await service.list_ai_systems()
    return systems


@router.get("/oversight-council")
async def get_oversight_council(db: Session = Depends(get_db)):
    """Get current oversight council members"""
    service = GovernanceService(db)
    council = await service.get_oversight_council()
    return council


@router.post("/citizen-report")
async def submit_citizen_report(
    report: CitizenReport,
    db: Session = Depends(get_db)
):
    """Submit a citizen report (anonymous or identified)"""
    service = GovernanceService(db)
    try:
        report_record = await service.create_citizen_report(
            report_type=report.report_type,
            description=report.description,
            entity_type=report.entity_type,
            entity_id=report.entity_id,
            evidence_urls=report.evidence_urls or [],
            anonymous=report.anonymous
        )
        return report_record
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/flagged-incidents")
async def get_flagged_incidents(
    status: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get flagged incidents requiring review"""
    service = GovernanceService(db)
    incidents = await service.get_flagged_incidents(
        status=status,
        limit=limit
    )
    return incidents


@router.post("/enforcement/trigger")
async def trigger_enforcement(
    incident_id: str,
    action: str,
    db: Session = Depends(get_db)
):
    """Trigger enforcement mechanism for an incident"""
    service = GovernanceService(db)
    try:
        result = await service.trigger_enforcement(
            incident_id=incident_id,
            action=action
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

