"""
Statistical analyzer for integrity and anomaly detection
"""
from typing import List, Dict, Optional
from datetime import datetime
import logging
import numpy as np
from collections import defaultdict

logger = logging.getLogger(__name__)


class StatisticalAnalyzer:
    """
    Statistical analyzer for:
    - Disparity detection
    - Time-series analysis
    - Budget pattern analysis
    - Outcome ratio analysis
    """
    
    def __init__(self):
        pass
    
    async def analyze(
        self,
        documents: List,
        parameters: Dict
    ) -> Dict:
        """Run statistical analysis on documents"""
        results = {
            "disparities": await self._detect_disparities(documents),
            "time_series": await self._analyze_time_series(documents),
            "outcome_ratios": await self._analyze_outcome_ratios(documents),
            "budget_patterns": await self._analyze_budget_patterns(documents)
        }
        
        return results
    
    async def _detect_disparities(self, documents: List) -> Dict:
        """Detect disparities in outcomes"""
        # Group by jurisdiction, entity type, etc.
        outcomes_by_jurisdiction = defaultdict(lambda: {"positive": 0, "negative": 0})
        
        for doc in documents:
            metadata = getattr(doc, 'record_metadata', {}) or {}
            jurisdiction = metadata.get('jurisdiction', 'unknown')
            outcome = metadata.get('outcome', 'unknown')
            
            if outcome in ['dismissed', 'acquitted', 'favorable']:
                outcomes_by_jurisdiction[jurisdiction]["positive"] += 1
            elif outcome in ['convicted', 'guilty', 'unfavorable']:
                outcomes_by_jurisdiction[jurisdiction]["negative"] += 1
        
        # Calculate disparity scores
        disparities = []
        for jur, counts in outcomes_by_jurisdiction.items():
            total = counts["positive"] + counts["negative"]
            if total > 0:
                positive_rate = counts["positive"] / total
                disparities.append({
                    "jurisdiction": jur,
                    "positive_rate": positive_rate,
                    "total_cases": total
                })
        
        return {
            "disparities": disparities,
            "count": len(disparities)
        }
    
    async def _analyze_time_series(self, documents: List) -> Dict:
        """Analyze time-series patterns"""
        # Group by date
        by_date = defaultdict(int)
        
        for doc in documents:
            created_at = getattr(doc, 'created_at', None)
            if created_at:
                date_key = created_at.date().isoformat()
                by_date[date_key] += 1
        
        # Calculate trends
        dates = sorted(by_date.keys())
        counts = [by_date[date] for date in dates]
        
        if len(counts) > 1:
            trend = "increasing" if counts[-1] > counts[0] else "decreasing"
            avg_change = (counts[-1] - counts[0]) / len(counts) if len(counts) > 0 else 0
        else:
            trend = "stable"
            avg_change = 0
        
        return {
            "dates": dates,
            "counts": counts,
            "trend": trend,
            "average_change": avg_change
        }
    
    async def _analyze_outcome_ratios(self, documents: List) -> Dict:
        """Analyze dismissal vs conviction ratios"""
        outcomes = defaultdict(int)
        
        for doc in documents:
            metadata = getattr(doc, 'record_metadata', {}) or {}
            outcome = metadata.get('outcome', 'unknown')
            outcomes[outcome] += 1
        
        total = sum(outcomes.values())
        
        if total > 0:
            dismissal_rate = outcomes.get('dismissed', 0) / total
            conviction_rate = outcomes.get('convicted', 0) / total
            
            return {
                "dismissal_rate": dismissal_rate,
                "conviction_rate": conviction_rate,
                "ratio": dismissal_rate / conviction_rate if conviction_rate > 0 else float('inf'),
                "total_cases": total
            }
        
        return {"error": "No outcome data"}
    
    async def _analyze_budget_patterns(self, documents: List) -> Dict:
        """Analyze budget patterns for misuse"""
        budget_items = []
        
        for doc in documents:
            metadata = getattr(doc, 'record_metadata', {}) or {}
            if 'budget' in metadata:
                budget_items.append(metadata['budget'])
        
        if not budget_items:
            return {"error": "No budget data"}
        
        # Calculate statistics
        amounts = [item.get('amount', 0) for item in budget_items if isinstance(item, dict)]
        
        if amounts:
            return {
                "total_budget": sum(amounts),
                "average": np.mean(amounts),
                "median": np.median(amounts),
                "std_dev": np.std(amounts),
                "max": max(amounts),
                "min": min(amounts),
                "count": len(amounts)
            }
        
        return {"error": "No valid budget amounts"}
    
    async def get_statistics(
        self,
        jurisdiction: Optional[str] = None,
        time_period: Optional[str] = None
    ) -> Dict:
        """Get overall statistics"""
        # This would query the database for actual statistics
        # Placeholder implementation
        return {
            "jurisdiction": jurisdiction or "all",
            "time_period": time_period or "all",
            "total_entities": 0,
            "total_cases": 0,
            "average_integrity_score": 0.0
        }

