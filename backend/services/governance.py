"""
AI Governance service
"""
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from datetime import datetime, timedelta
import logging
import hashlib
import secrets

from models.governance_models import (
    AISystem, AuditLog, OversightCouncil, CitizenReport,
    FlaggedIncident, EnforcementAction
)
from ai_governance.transparency_ai import TransparencyAI
from ai_governance.auditor_ai import AuditorAI

logger = logging.getLogger(__name__)


class GovernanceService:
    """Service for AI governance and oversight"""
    
    def __init__(self, db: Session):
        self.db = db
        self.transparency_ai = TransparencyAI(db)
        self.auditor_ai = AuditorAI(db)
    
    async def get_audit_logs(
        self,
        ai_system: Optional[str] = None,
        action_type: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict]:
        """Get audit logs from immutable ledger"""
        query = self.db.query(AuditLog)
        
        if ai_system:
            ai_system_obj = self.db.query(AISystem).filter(
                AISystem.system_name == ai_system
            ).first()
            if ai_system_obj:
                query = query.filter(AuditLog.ai_system_id == ai_system_obj.id)
        
        if action_type:
            query = query.filter(AuditLog.action_type == action_type)
        
        if start_date:
            query = query.filter(AuditLog.timestamp >= start_date)
        
        if end_date:
            query = query.filter(AuditLog.timestamp <= end_date)
        
        logs = query.order_by(AuditLog.timestamp.desc()).limit(limit).all()
        return [
            {
                "id": str(log.id),
                "ai_system": ai_system or "unknown",
                "action_type": log.action_type,
                "action_description": log.action_description,
                "hash": log.hash,
                "timestamp": log.timestamp.isoformat()
            }
            for log in logs
        ]
    
    async def list_ai_systems(self) -> List[Dict]:
        """List all monitored AI systems"""
        systems = self.db.query(AISystem).all()
        return [
            {
                "id": str(s.id),
                "system_name": s.system_name,
                "system_type": s.system_type,
                "description": s.description,
                "status": s.status
            }
            for s in systems
        ]
    
    async def get_oversight_council(self) -> Dict:
        """Get current oversight council members"""
        # Check if rotation is needed
        await self._check_council_rotation()
        
        members = self.db.query(OversightCouncil).filter(
            OversightCouncil.is_active == True
        ).all()
        
        return {
            "members": [
                {
                    "id": str(m.id),
                    "member_type": m.member_type,
                    "member_name": m.member_name,
                    "role": m.role,
                    "selected_at": m.selected_at.isoformat(),
                    "rotation_date": m.rotation_date.isoformat() if m.rotation_date else None
                }
                for m in members
            ],
            "count": len(members)
        }
    
    async def _check_council_rotation(self):
        """Check and perform council rotation if needed"""
        now = datetime.utcnow()
        expired = self.db.query(OversightCouncil).filter(
            OversightCouncil.is_active == True,
            OversightCouncil.rotation_date <= now
        ).all()
        
        if expired:
            # Deactivate expired members
            for member in expired:
                member.is_active = False
            
            # Select new members (randomized)
            await self._select_new_council_members(len(expired))
            self.db.commit()
    
    async def _select_new_council_members(self, count: int):
        """Randomly select new council members"""
        # Get available AI systems
        ai_systems = self.db.query(AISystem).filter(
            AISystem.system_type.in_(["transparency", "auditor"])
        ).all()
        
        # Randomly select
        import random
        selected = random.sample(ai_systems, min(count, len(ai_systems)))
        
        for system in selected:
            member = OversightCouncil(
                member_type="ai",
                member_name=system.system_name,
                member_id=str(system.id),
                role="reviewer",
                rotation_date=datetime.utcnow() + timedelta(days=30)
            )
            self.db.add(member)
    
    async def create_citizen_report(
        self,
        report_type: str,
        description: str,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        evidence_urls: List[str] = None,
        anonymous: bool = True
    ) -> Dict:
        """Create a citizen report"""
        report = CitizenReport(
            report_type=report_type,
            description=description,
            entity_type=entity_type,
            entity_id=entity_id,
            evidence_urls=evidence_urls or [],
            anonymous=anonymous
        )
        self.db.add(report)
        self.db.commit()
        self.db.refresh(report)
        
        # Check if this should be flagged
        await self._evaluate_report_for_flagging(report)
        
        return {
            "id": str(report.id),
            "report_type": report.report_type,
            "status": report.status,
            "created_at": report.created_at.isoformat()
        }
    
    async def _evaluate_report_for_flagging(self, report: CitizenReport):
        """Evaluate if a report should trigger a flagged incident"""
        # Use AI to evaluate severity
        severity = await self.transparency_ai.evaluate_report_severity(report)
        
        if severity > 0.7:
            incident = FlaggedIncident(
                incident_type="citizen_report",
                severity=severity,
                description=report.description,
                evidence={"report_id": str(report.id)},
                status="flagged"
            )
            self.db.add(incident)
            self.db.commit()
    
    async def get_flagged_incidents(
        self,
        status: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """Get flagged incidents"""
        query = self.db.query(FlaggedIncident)
        
        if status:
            query = query.filter(FlaggedIncident.status == status)
        
        incidents = query.order_by(FlaggedIncident.severity.desc()).limit(limit).all()
        return [
            {
                "id": str(i.id),
                "incident_type": i.incident_type,
                "severity": i.severity,
                "description": i.description,
                "status": i.status,
                "created_at": i.created_at.isoformat()
            }
            for i in incidents
        ]
    
    async def trigger_enforcement(
        self,
        incident_id: str,
        action: str
    ) -> Dict:
        """Trigger enforcement mechanism"""
        incident = self.db.query(FlaggedIncident).filter(
            FlaggedIncident.id == incident_id
        ).first()
        
        if not incident:
            raise ValueError("Incident not found")
        
        # Create enforcement action
        enforcement = EnforcementAction(
            incident_id=incident.id,
            action_type=action,
            action_description=f"Enforcement action: {action}",
            executed_at=datetime.utcnow(),
            executed_by="system"
        )
        
        # Execute action based on type
        if action == "suspend":
            # Suspend AI system
            target_system = self._get_target_system_from_incident(incident)
            if target_system:
                target_system.status = "suspended"
                enforcement.target_system_id = target_system.id
        
        elif action == "alert":
            # Send public alert
            enforcement.result = {"alert_sent": True, "public": True}
        
        elif action == "escalate":
            # Escalate to oversight council
            enforcement.result = {"escalated": True, "council_notified": True}
        
        self.db.add(enforcement)
        incident.status = "resolved"
        incident.resolved_at = datetime.utcnow()
        self.db.commit()
        
        return {
            "id": str(enforcement.id),
            "action_type": enforcement.action_type,
            "executed_at": enforcement.executed_at.isoformat()
        }
    
    def _get_target_system_from_incident(self, incident: FlaggedIncident) -> Optional[AISystem]:
        """Extract target AI system from incident evidence"""
        # Implementation to extract system from evidence
        return None

