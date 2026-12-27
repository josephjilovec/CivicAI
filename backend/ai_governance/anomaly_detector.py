"""
Anomaly detector for identifying unusual patterns
"""
from typing import List, Dict, Optional
import logging
import numpy as np
from sklearn.ensemble import IsolationForest
from collections import defaultdict

logger = logging.getLogger(__name__)


class AnomalyDetector:
    """
    Anomaly detector using statistical and ML methods:
    - Statistical outliers
    - Behavioral anomalies
    - Temporal anomalies
    """
    
    def __init__(self):
        self.isolation_forest = IsolationForest(contamination=0.1, random_state=42)
    
    async def detect(
        self,
        documents: List,
        parameters: Dict
    ) -> List[Dict]:
        """Detect anomalies in documents"""
        anomalies = []
        
        # Statistical anomalies
        statistical = await self._detect_statistical_anomalies(documents)
        anomalies.extend(statistical)
        
        # Behavioral anomalies
        behavioral = await self._detect_behavioral_anomalies(documents)
        anomalies.extend(behavioral)
        
        # Temporal anomalies
        temporal = await self._detect_temporal_anomalies(documents)
        anomalies.extend(temporal)
        
        return anomalies
    
    async def _detect_statistical_anomalies(self, documents: List) -> List[Dict]:
        """Detect statistical outliers"""
        anomalies = []
        
        # Extract numerical features
        features = []
        for doc in documents:
            metadata = getattr(doc, 'record_metadata', {}) or {}
            # Extract relevant numerical features
            feature_vector = [
                metadata.get('value', 0),
                metadata.get('count', 0),
                metadata.get('duration', 0)
            ]
            features.append(feature_vector)
        
        if len(features) < 3:
            return anomalies
        
        # Use Isolation Forest
        try:
            X = np.array(features)
            predictions = self.isolation_forest.fit_predict(X)
            
            for i, pred in enumerate(predictions):
                if pred == -1:  # Anomaly
                    anomalies.append({
                        "anomaly_type": "statistical",
                        "category": "outlier",
                        "description": "Statistical outlier detected",
                        "severity": 0.7,
                        "evidence": {"document_index": i}
                    })
        except Exception as e:
            logger.error(f"Error in statistical anomaly detection: {e}")
        
        return anomalies
    
    async def _detect_behavioral_anomalies(self, documents: List) -> List[Dict]:
        """Detect behavioral anomalies"""
        anomalies = []
        
        # Group by entity
        entity_activities = defaultdict(list)
        
        for doc in documents:
            metadata = getattr(doc, 'record_metadata', {}) or {}
            entity_id = metadata.get('entity_id')
            if entity_id:
                entity_activities[entity_id].append(doc)
        
        # Check for unusual activity patterns
        for entity_id, docs in entity_activities.items():
            if len(docs) > 10:  # High activity
                # Check if activity is unusual compared to baseline
                activity_rate = len(docs) / 30  # per day (assuming 30 day window)
                
                if activity_rate > 1.0:  # More than 1 per day
                    anomalies.append({
                        "anomaly_type": "behavioral",
                        "category": "high_activity",
                        "description": f"Unusually high activity for entity {entity_id}",
                        "severity": min(0.5 + (activity_rate - 1.0) * 0.2, 1.0),
                        "evidence": {"entity_id": entity_id, "activity_rate": activity_rate}
                    })
        
        return anomalies
    
    async def _detect_temporal_anomalies(self, documents: List) -> List[Dict]:
        """Detect temporal anomalies (spikes, gaps)"""
        anomalies = []
        
        # Group by date
        by_date = defaultdict(int)
        
        for doc in documents:
            created_at = getattr(doc, 'created_at', None)
            if created_at:
                date_key = created_at.date()
                by_date[date_key] += 1
        
        if len(by_date) < 2:
            return anomalies
        
        counts = list(by_date.values())
        mean_count = np.mean(counts)
        std_count = np.std(counts)
        
        # Detect spikes (more than 2 standard deviations above mean)
        for date, count in by_date.items():
            if std_count > 0 and count > mean_count + 2 * std_count:
                anomalies.append({
                    "anomaly_type": "temporal",
                    "category": "spike",
                    "description": f"Unusual spike in activity on {date}",
                    "severity": min(0.6 + (count - mean_count) / std_count * 0.1, 1.0),
                    "evidence": {"date": str(date), "count": count, "mean": mean_count}
                })
        
        return anomalies

