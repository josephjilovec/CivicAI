"""
AuditorAI - Monitors TransparencyAI and ensures log integrity
"""
from sqlalchemy.orm import Session
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import logging
import hashlib
import json

from models.governance_models import AISystem, AuditLog, FlaggedIncident
from ai_governance.transparency_ai import TransparencyAI

logger = logging.getLogger(__name__)


class AuditorAI:
    """
    AuditorAI monitors TransparencyAI to ensure:
    - Logs are not tampered with
    - No logs are missing
    - Hash chain is intact
    - TransparencyAI is functioning correctly
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.system_name = "AuditorAI"
        self.transparency_ai = TransparencyAI(db)
        self._ensure_system_registered()
    
    def _ensure_system_registered(self):
        """Ensure AuditorAI is registered"""
        system = self.db.query(AISystem).filter(
            AISystem.system_name == self.system_name
        ).first()
        
        if not system:
            system = AISystem(
                system_name=self.system_name,
                system_type="auditor",
                description="Monitors TransparencyAI for integrity and tampering",
                status="active"
            )
            self.db.add(system)
            self.db.commit()
            logger.info("AuditorAI registered")
    
    async def audit_logs(self, system_name: Optional[str] = None) -> Dict:
        """
        Audit all logs or logs for a specific system
        Checks for tampering, missing entries, and hash chain integrity
        """
        if system_name:
            systems = [self.db.query(AISystem).filter(
                AISystem.system_name == system_name
            ).first()]
        else:
            systems = self.db.query(AISystem).all()
        
        audit_results = {
            "audited_systems": [],
            "total_issues": 0,
            "tampering_detected": False,
            "missing_logs": False,
            "hash_chain_broken": False
        }
        
        for system in systems:
            if not system:
                continue
            
            result = await self._audit_system_logs(system)
            audit_results["audited_systems"].append(result)
            
            if result["issues"]:
                audit_results["total_issues"] += len(result["issues"])
                if any("tampering" in issue.lower() for issue in result["issues"]):
                    audit_results["tampering_detected"] = True
                if any("missing" in issue.lower() for issue in result["issues"]):
                    audit_results["missing_logs"] = True
                if any("hash" in issue.lower() for issue in result["issues"]):
                    audit_results["hash_chain_broken"] = True
        
        # Log audit action
        await self.transparency_ai.log_action(
            target_system="AuditorAI",
            action_type="audit",
            action_description=f"Audited logs for {len(systems)} systems",
            output_data=audit_results
        )
        
        # Flag if issues detected
        if audit_results["total_issues"] > 0:
            await self._flag_audit_issues(audit_results)
        
        return audit_results
    
    async def _audit_system_logs(self, system: AISystem) -> Dict:
        """Audit logs for a specific system"""
        logs = self.db.query(AuditLog).filter(
            AuditLog.ai_system_id == system.id
        ).order_by(AuditLog.timestamp.asc()).all()
        
        issues = []
        
        # Check hash chain integrity
        previous_hash = None
        for i, log in enumerate(logs):
            # Verify hash
            log_data = {
                "id": str(log.id),
                "ai_system_id": str(log.ai_system_id),
                "action_type": log.action_type,
                "action_description": log.action_description,
                "input_data": log.input_data,
                "output_data": log.output_data,
                "previous_hash": log.previous_hash,
                "timestamp": log.timestamp.isoformat()
            }
            
            calculated_hash = self._calculate_hash(log_data)
            
            if log.hash != calculated_hash:
                issues.append(f"Hash mismatch at log {log.id} - possible tampering")
            
            # Check chain
            if previous_hash and log.previous_hash != previous_hash:
                issues.append(f"Hash chain broken at log {log.id}")
            
            previous_hash = log.hash
        
        # Check for gaps in timestamps (potential missing logs)
        for i in range(len(logs) - 1):
            time_diff = (logs[i + 1].timestamp - logs[i].timestamp).total_seconds()
            # If gap is suspiciously large (e.g., > 1 hour), flag it
            if time_diff > 3600:
                issues.append(f"Large time gap between logs {logs[i].id} and {logs[i+1].id}")
        
        return {
            "system_name": system.system_name,
            "total_logs": len(logs),
            "issues": issues,
            "integrity_status": "ok" if not issues else "compromised"
        }
    
    async def _flag_audit_issues(self, audit_results: Dict):
        """Flag audit issues as incidents"""
        incident = FlaggedIncident(
            incident_type="audit_issue",
            severity=0.8 if audit_results["tampering_detected"] else 0.6,
            description=f"Audit detected {audit_results['total_issues']} issues",
            evidence={"audit_results": audit_results},
            status="flagged"
        )
        self.db.add(incident)
        self.db.commit()
        logger.warning(f"Flagged audit issues: {audit_results['total_issues']} issues detected")
    
    def _calculate_hash(self, data: Dict) -> str:
        """Calculate SHA-256 hash"""
        data_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(data_str.encode()).hexdigest()
    
    async def verify_log_entry(self, log_id: str) -> Dict:
        """Verify a specific log entry"""
        log = self.db.query(AuditLog).filter(AuditLog.id == log_id).first()
        
        if not log:
            return {"valid": False, "error": "Log not found"}
        
        # Recalculate hash
        log_data = {
            "id": str(log.id),
            "ai_system_id": str(log.ai_system_id),
            "action_type": log.action_type,
            "action_description": log.action_description,
            "input_data": log.input_data,
            "output_data": log.output_data,
            "previous_hash": log.previous_hash,
            "timestamp": log.timestamp.isoformat()
        }
        
        calculated_hash = self._calculate_hash(log_data)
        is_valid = log.hash == calculated_hash
        
        # Check previous log if exists
        previous_valid = True
        if log.previous_hash:
            previous_log = self.db.query(AuditLog).filter(
                AuditLog.hash == log.previous_hash
            ).first()
            if not previous_log:
                previous_valid = False
        
        return {
            "valid": is_valid and previous_valid,
            "log_id": log_id,
            "hash_match": is_valid,
            "chain_valid": previous_valid
        }
    
    async def get_integrity_report(self) -> Dict:
        """Generate comprehensive integrity report"""
        all_systems = self.db.query(AISystem).all()
        
        report = {
            "generated_at": datetime.utcnow().isoformat(),
            "systems_audited": len(all_systems),
            "system_reports": []
        }
        
        for system in all_systems:
            system_report = await self._audit_system_logs(system)
            report["system_reports"].append(system_report)
        
        # Overall integrity score
        total_issues = sum(len(r["issues"]) for r in report["system_reports"])
        report["overall_integrity"] = "good" if total_issues == 0 else "compromised"
        report["total_issues"] = total_issues
        
        return report

