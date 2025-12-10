"""
TransparencyAI - Monitors all AI actions and logs them in immutable ledger
"""
import hashlib
import json
from datetime import datetime
from sqlalchemy.orm import Session
from typing import Dict, Optional, Any
import logging

from models.governance_models import AISystem, AuditLog, CitizenReport

logger = logging.getLogger(__name__)


class TransparencyAI:
    """
    TransparencyAI monitors all AI systems and logs their actions
    in an immutable ledger for public transparency
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.system_name = "TransparencyAI"
        self._ensure_system_registered()
    
    def _ensure_system_registered(self):
        """Ensure TransparencyAI is registered as a monitored system"""
        system = self.db.query(AISystem).filter(
            AISystem.system_name == self.system_name
        ).first()
        
        if not system:
            system = AISystem(
                system_name=self.system_name,
                system_type="transparency",
                description="Monitors all AI systems and logs actions in immutable ledger",
                status="active"
            )
            self.db.add(system)
            self.db.commit()
            logger.info("TransparencyAI registered")
    
    async def log_action(
        self,
        target_system: str,
        action_type: str,
        action_description: str,
        input_data: Optional[Dict] = None,
        output_data: Optional[Dict] = None
    ) -> AuditLog:
        """
        Log an action from a monitored AI system
        Creates an immutable log entry with cryptographic hash
        """
        # Get target system
        target = self.db.query(AISystem).filter(
            AISystem.system_name == target_system
        ).first()
        
        if not target:
            # Register unknown system
            target = AISystem(
                system_name=target_system,
                system_type="unknown",
                status="monitoring"
            )
            self.db.add(target)
            self.db.commit()
            self.db.refresh(target)
        
        # Get previous log entry for chaining
        previous_log = self.db.query(AuditLog).filter(
            AuditLog.ai_system_id == target.id
        ).order_by(AuditLog.timestamp.desc()).first()
        
        previous_hash = previous_log.hash if previous_log else None
        
        # Create log entry
        log_entry = AuditLog(
            ai_system_id=target.id,
            action_type=action_type,
            action_description=action_description,
            input_data=input_data or {},
            output_data=output_data or {},
            previous_hash=previous_hash,
            timestamp=datetime.utcnow()
        )
        
        # Calculate hash (before adding to DB to get ID)
        self.db.add(log_entry)
        self.db.flush()  # Get ID without committing
        
        # Create hash of log entry
        log_data = {
            "id": str(log_entry.id),
            "ai_system_id": str(log_entry.ai_system_id),
            "action_type": log_entry.action_type,
            "action_description": log_entry.action_description,
            "input_data": log_entry.input_data,
            "output_data": log_entry.output_data,
            "previous_hash": log_entry.previous_hash,
            "timestamp": log_entry.timestamp.isoformat()
        }
        
        log_entry.hash = self._calculate_hash(log_data)
        
        self.db.commit()
        logger.info(f"Logged action: {action_type} from {target_system}")
        
        return log_entry
    
    async def evaluate_report_severity(self, report: CitizenReport) -> float:
        """
        Evaluate the severity of a citizen report
        Returns a score from 0.0 to 1.0
        """
        # Simple heuristic-based evaluation
        # In production, this would use NLP/ML models
        
        severity = 0.5  # Base severity
        
        # Increase severity based on report type
        if report.report_type in ["abuse", "misconduct", "violation"]:
            severity += 0.2
        
        # Increase if evidence provided
        if report.evidence_urls and len(report.evidence_urls) > 0:
            severity += 0.1
        
        # Increase if entity identified
        if report.entity_id:
            severity += 0.1
        
        # Cap at 1.0
        return min(severity, 1.0)
    
    async def flag_anomaly(
        self,
        anomaly_type: str,
        description: str,
        evidence: Dict,
        severity: float
    ) -> Dict:
        """Flag an anomaly detected in AI system behavior"""
        # Log the flagging action
        await self.log_action(
            target_system="system",
            action_type="anomaly_detection",
            action_description=f"Anomaly flagged: {anomaly_type} - {description}",
            input_data={"anomaly_type": anomaly_type, "evidence": evidence},
            output_data={"severity": severity, "flagged": True}
        )
        
        return {
            "flagged": True,
            "anomaly_type": anomaly_type,
            "severity": severity
        }
    
    def _calculate_hash(self, data: Dict) -> str:
        """Calculate SHA-256 hash of data"""
        data_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(data_str.encode()).hexdigest()
    
    async def get_system_activity_summary(
        self,
        system_name: str,
        days: int = 7
    ) -> Dict:
        """Get summary of system activity"""
        from datetime import timedelta
        
        target = self.db.query(AISystem).filter(
            AISystem.system_name == system_name
        ).first()
        
        if not target:
            return {"error": "System not found"}
        
        start_date = datetime.utcnow() - timedelta(days=days)
        
        logs = self.db.query(AuditLog).filter(
            AuditLog.ai_system_id == target.id,
            AuditLog.timestamp >= start_date
        ).all()
        
        return {
            "system_name": system_name,
            "total_actions": len(logs),
            "action_types": self._count_action_types(logs),
            "time_period_days": days
        }
    
    def _count_action_types(self, logs: list) -> Dict:
        """Count actions by type"""
        counts = {}
        for log in logs:
            counts[log.action_type] = counts.get(log.action_type, 0) + 1
        return counts

