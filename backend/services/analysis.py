"""
Analysis service for pattern detection, anomaly detection, and statistical analysis
"""
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from datetime import datetime
import logging

from models.data_models import Analysis, Pattern, Anomaly, Entity, Document
from ai_governance.nlp_analyzer import NLPAnalyzer
from ai_governance.statistical_analyzer import StatisticalAnalyzer
from ai_governance.anomaly_detector import AnomalyDetector

logger = logging.getLogger(__name__)


class AnalysisService:
    """Service for running analyses"""
    
    def __init__(self, db: Session):
        self.db = db
        self.nlp_analyzer = NLPAnalyzer()
        self.statistical_analyzer = StatisticalAnalyzer()
        self.anomaly_detector = AnomalyDetector()
    
    async def run_analysis(
        self,
        data_source_ids: List[str],
        analysis_type: str,
        parameters: Dict
    ) -> Analysis:
        """Run analysis on data sources"""
        from models.data_models import DataSource
        
        # Get data sources
        sources = self.db.query(DataSource).filter(
            DataSource.id.in_(data_source_ids)
        ).all()
        
        if len(sources) != len(set(data_source_ids)):
            raise ValueError("One or more source IDs not found")
        # Create analysis record
        analysis = Analysis(
            data_source_id=sources[0].id if sources else None,
            analysis_type=analysis_type,
            status="running",
            parameters=parameters
        )
        self.db.add(analysis)
        self.db.commit()
        
        try:
            # Get documents from sources
            documents = []
            for source in sources:
                docs = self.db.query(Document).filter(
                    Document.data_source_id == source.id
                ).all()
                documents.extend(docs)
            
            # Run analysis based on type
            if analysis_type == "pattern":
                results = await self._run_pattern_analysis(documents, parameters)
            elif analysis_type == "anomaly":
                results = await self._run_anomaly_analysis(documents, parameters)
            elif analysis_type == "statistical":
                results = await self._run_statistical_analysis(documents, parameters)
            elif analysis_type == "nlp":
                results = await self._run_nlp_analysis(documents, parameters)
            else:
                raise ValueError(f"Unknown analysis type: {analysis_type}")
            
            analysis.results = {**results, "qualification": "Exploratory heuristic results; not evidence of misconduct. Validate source quality and context."}
            analysis.status = "completed"
            analysis.completed_at = datetime.utcnow()
            self.db.commit()
            
        except Exception as e:
            logger.error(f"Error running analysis: {e}")
            analysis.status = "failed"
            analysis.results = {"error": str(e)}
            self.db.commit()
        
        return analysis
    
    async def _run_pattern_analysis(self, documents: List[Document], parameters: Dict) -> Dict:
        """Run pattern detection analysis"""
        patterns = []
        for doc in documents:
            doc_patterns = await self.nlp_analyzer.detect_patterns(doc.content)
            patterns.extend(doc_patterns)
        
        return {"patterns": patterns, "count": len(patterns)}
    
    async def _run_anomaly_analysis(self, documents: List[Document], parameters: Dict) -> Dict:
        """Run anomaly detection analysis"""
        anomalies = await self.anomaly_detector.detect(documents, parameters)
        return {"anomalies": anomalies, "count": len(anomalies)}
    
    async def _run_statistical_analysis(self, documents: List[Document], parameters: Dict) -> Dict:
        """Run statistical analysis"""
        stats = await self.statistical_analyzer.analyze(documents, parameters)
        return stats
    
    async def _run_nlp_analysis(self, documents: List[Document], parameters: Dict) -> Dict:
        """Run NLP analysis"""
        results = []
        for doc in documents:
            analysis = await self.nlp_analyzer.analyze(doc.content)
            results.append({
                "document_id": str(doc.id),
                "analysis": analysis
            })
        return {"results": results}
    
    async def get_patterns(
        self,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """Get detected patterns"""
        query = self.db.query(Pattern)
        
        if entity_id:
            query = query.join(Entity).filter(Entity.id == entity_id)
        elif entity_type:
            query = query.join(Entity).filter(Entity.entity_type == entity_type)
        
        patterns = query.limit(limit).all()
        return [
            {
                "id": str(p.id),
                "entity_id": str(p.entity_id),
                "pattern_type": p.pattern_type,
                "description": p.description,
                "confidence": p.confidence,
                "created_at": p.created_at.isoformat()
            }
            for p in patterns
        ]
    
    async def get_anomalies(
        self,
        threshold: float = 0.7,
        category: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """Get detected anomalies"""
        query = self.db.query(Anomaly).filter(Anomaly.severity >= threshold)
        
        if category:
            query = query.filter(Anomaly.category == category)
        
        anomalies = query.order_by(Anomaly.severity.desc()).limit(limit).all()
        return [
            {
                "id": str(a.id),
                "entity_id": str(a.entity_id) if a.entity_id else None,
                "anomaly_type": a.anomaly_type,
                "category": a.category,
                "description": a.description,
                "severity": a.severity,
                "created_at": a.created_at.isoformat()
            }
            for a in anomalies
        ]
    
    async def get_statistics(
        self,
        jurisdiction: Optional[str] = None,
        time_period: Optional[str] = None
    ) -> Dict:
        """Get statistical analysis"""
        return await self.statistical_analyzer.get_statistics(
            jurisdiction=jurisdiction,
            time_period=time_period
        )
    
    async def get_integrity_scores(
        self,
        entity_type: str,
        entity_id: Optional[str] = None
    ) -> Dict:
        """Get integrity scores for entities"""
        query = self.db.query(Entity).filter(Entity.entity_type == entity_type)
        
        if entity_id:
            query = query.filter(Entity.id == entity_id)
        
        entities = query.all()
        return {
            "entities": [
                {
                    "id": str(e.id),
                    "name": e.name,
                    "integrity_score": e.integrity_score,
                    "risk_score": e.risk_score
                }
                for e in entities
            ]
        }

