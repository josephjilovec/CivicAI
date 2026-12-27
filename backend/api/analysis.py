"""
Analysis and pattern detection endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, Field
from uuid import UUID
from typing import Literal
from datetime import datetime

from core.database import get_db
from services.analysis import AnalysisService

router = APIRouter()


class AnalysisRequest(BaseModel):
    """Request model for analysis"""
    data_source_ids: List[UUID] = Field(min_length=1, max_length=100)
    analysis_type: Literal["pattern", "anomaly", "statistical", "nlp"]
    parameters: Optional[dict] = None


class AnalysisResponse(BaseModel):
    """Response model for analysis"""
    analysis_id: str
    status: str
    results: Optional[dict] = None
    created_at: datetime


@router.post("/run", response_model=AnalysisResponse)
async def run_analysis(
    request: AnalysisRequest,
    db: Session = Depends(get_db)
):
    """Run analysis on specified data sources"""
    try:
        service = AnalysisService(db)
        analysis = await service.run_analysis(
            data_source_ids=request.data_source_ids,
            analysis_type=request.analysis_type,
            parameters=request.parameters or {}
        )
        
        return AnalysisResponse(
            analysis_id=str(analysis.id),
            status=analysis.status,
            results=analysis.results,
            created_at=analysis.created_at
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/patterns")
async def get_patterns(
    entity_type: Optional[str] = None,  # officer, judge, prosecutor, agency
    entity_id: Optional[UUID] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get detected patterns"""
    service = AnalysisService(db)
    patterns = await service.get_patterns(
        entity_type=entity_type,
        entity_id=entity_id,
        limit=limit
    )
    return patterns


@router.get("/anomalies")
async def get_anomalies(
    threshold: float = Query(0.7, ge=0.0, le=1.0),
    category: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get detected anomalies"""
    service = AnalysisService(db)
    anomalies = await service.get_anomalies(
        threshold=threshold,
        category=category,
        limit=limit
    )
    return anomalies


@router.get("/statistics")
async def get_statistics(
    jurisdiction: Optional[str] = None,
    time_period: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get statistical analysis"""
    service = AnalysisService(db)
    stats = await service.get_statistics(
        jurisdiction=jurisdiction,
        time_period=time_period
    )
    return stats


@router.get("/integrity-scores")
async def get_integrity_scores(
    entity_type: str,
    entity_id: Optional[UUID] = None,
    db: Session = Depends(get_db)
):
    """Get integrity scores for entities"""
    service = AnalysisService(db)
    scores = await service.get_integrity_scores(
        entity_type=entity_type,
        entity_id=entity_id
    )
    return scores

