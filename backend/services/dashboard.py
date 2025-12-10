"""
Dashboard service
"""
from sqlalchemy.orm import Session
from typing import Optional, Dict, List
from datetime import datetime, timedelta
import logging

from models.data_models import Entity, Anomaly, Pattern, Analysis
from models.governance_models import FlaggedIncident, AuditLog

logger = logging.getLogger(__name__)


class DashboardService:
    """Service for dashboard data"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def get_overview(
        self,
        jurisdiction: Optional[str] = None,
        time_period: str = "30d"
    ) -> Dict:
        """Get dashboard overview statistics"""
        # Parse time period
        days = self._parse_time_period(time_period)
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Get statistics
        total_entities = self.db.query(Entity).count()
        total_anomalies = self.db.query(Anomaly).filter(
            Anomaly.created_at >= start_date
        ).count()
        total_patterns = self.db.query(Pattern).filter(
            Pattern.created_at >= start_date
        ).count()
        total_incidents = self.db.query(FlaggedIncident).filter(
            FlaggedIncident.created_at >= start_date
        ).count()
        
        # High-risk entities
        high_risk = self.db.query(Entity).filter(
            Entity.risk_score >= 0.7
        ).count()
        
        return {
            "total_entities": total_entities,
            "total_anomalies": total_anomalies,
            "total_patterns": total_patterns,
            "total_incidents": total_incidents,
            "high_risk_entities": high_risk,
            "time_period": time_period,
            "start_date": start_date.isoformat()
        }
    
    async def get_trends(
        self,
        metric: str,
        entity_type: Optional[str] = None,
        days: int = 90
    ) -> Dict:
        """Get trend data"""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        if metric == "anomalies":
            query = self.db.query(Anomaly).filter(Anomaly.created_at >= start_date)
            if entity_type:
                query = query.join(Entity).filter(Entity.entity_type == entity_type)
            
            anomalies = query.all()
            # Group by date
            trends = self._group_by_date(anomalies, "created_at")
        
        elif metric == "patterns":
            query = self.db.query(Pattern).filter(Pattern.created_at >= start_date)
            if entity_type:
                query = query.join(Entity).filter(Entity.entity_type == entity_type)
            
            patterns = query.all()
            trends = self._group_by_date(patterns, "created_at")
        
        elif metric == "integrity_scores":
            query = self.db.query(Entity)
            if entity_type:
                query = query.filter(Entity.entity_type == entity_type)
            
            entities = query.all()
            trends = {
                "average_integrity": sum(e.integrity_score for e in entities) / len(entities) if entities else 0,
                "average_risk": sum(e.risk_score for e in entities) / len(entities) if entities else 0
            }
        
        else:
            trends = {}
        
        return {
            "metric": metric,
            "trends": trends,
            "days": days
        }
    
    async def get_risk_indicators(
        self,
        entity_type: Optional[str] = None,
        threshold: float = 0.7,
        limit: int = 50
    ) -> List[Dict]:
        """Get risk indicators"""
        query = self.db.query(Entity).filter(Entity.risk_score >= threshold)
        
        if entity_type:
            query = query.filter(Entity.entity_type == entity_type)
        
        entities = query.order_by(Entity.risk_score.desc()).limit(limit).all()
        
        return [
            {
                "id": str(e.id),
                "entity_type": e.entity_type,
                "name": e.name,
                "risk_score": e.risk_score,
                "integrity_score": e.integrity_score,
                "jurisdiction": e.jurisdiction
            }
            for e in entities
        ]
    
    async def get_integrity_map(self, jurisdiction: Optional[str] = None) -> Dict:
        """Get integrity scores mapped by jurisdiction"""
        query = self.db.query(Entity)
        
        if jurisdiction:
            query = query.filter(Entity.jurisdiction == jurisdiction)
        
        entities = query.all()
        
        # Group by jurisdiction
        jurisdiction_scores = {}
        for entity in entities:
            if entity.jurisdiction not in jurisdiction_scores:
                jurisdiction_scores[entity.jurisdiction] = {
                    "entities": [],
                    "average_integrity": 0,
                    "average_risk": 0
                }
            jurisdiction_scores[entity.jurisdiction]["entities"].append(entity)
        
        # Calculate averages
        for jur, data in jurisdiction_scores.items():
            entities_list = data["entities"]
            data["average_integrity"] = sum(e.integrity_score for e in entities_list) / len(entities_list)
            data["average_risk"] = sum(e.risk_score for e in entities_list) / len(entities_list)
            data["count"] = len(entities_list)
        
        return {
            "jurisdictions": jurisdiction_scores
        }
    
    async def get_recent_activity(self, limit: int = 20) -> List[Dict]:
        """Get recent system activity"""
        activities = []
        
        # Recent audit logs
        logs = self.db.query(AuditLog).order_by(
            AuditLog.timestamp.desc()
        ).limit(limit // 2).all()
        
        for log in logs:
            activities.append({
                "type": "audit_log",
                "description": log.action_description,
                "timestamp": log.timestamp.isoformat()
            })
        
        # Recent incidents
        incidents = self.db.query(FlaggedIncident).order_by(
            FlaggedIncident.created_at.desc()
        ).limit(limit // 2).all()
        
        for incident in incidents:
            activities.append({
                "type": "incident",
                "description": incident.description,
                "severity": incident.severity,
                "timestamp": incident.created_at.isoformat()
            })
        
        # Sort by timestamp and return top N
        activities.sort(key=lambda x: x["timestamp"], reverse=True)
        return activities[:limit]
    
    def _parse_time_period(self, time_period: str) -> int:
        """Parse time period string to days"""
        if time_period.endswith("d"):
            return int(time_period[:-1])
        elif time_period.endswith("w"):
            return int(time_period[:-1]) * 7
        elif time_period.endswith("m"):
            return int(time_period[:-1]) * 30
        elif time_period.endswith("y"):
            return int(time_period[:-1]) * 365
        return 30
    
    def _group_by_date(self, items: List, date_field: str) -> Dict:
        """Group items by date"""
        grouped = {}
        for item in items:
            date = getattr(item, date_field).date().isoformat()
            if date not in grouped:
                grouped[date] = 0
            grouped[date] += 1
        return grouped

