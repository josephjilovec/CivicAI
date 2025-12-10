"""
Dashboard data endpoints
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta

from core.database import get_db
from services.dashboard import DashboardService

router = APIRouter()


@router.get("/overview")
async def get_dashboard_overview(
    jurisdiction: Optional[str] = None,
    time_period: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get dashboard overview statistics"""
    service = DashboardService(db)
    overview = await service.get_overview(
        jurisdiction=jurisdiction,
        time_period=time_period or "30d"
    )
    return overview


@router.get("/trends")
async def get_trends(
    metric: str,
    entity_type: Optional[str] = None,
    days: int = Query(90, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Get trend data for a specific metric"""
    service = DashboardService(db)
    trends = await service.get_trends(
        metric=metric,
        entity_type=entity_type,
        days=days
    )
    return trends


@router.get("/risk-indicators")
async def get_risk_indicators(
    entity_type: Optional[str] = None,
    threshold: float = Query(0.7, ge=0.0, le=1.0),
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get risk indicators for entities"""
    service = DashboardService(db)
    indicators = await service.get_risk_indicators(
        entity_type=entity_type,
        threshold=threshold,
        limit=limit
    )
    return indicators


@router.get("/integrity-map")
async def get_integrity_map(
    jurisdiction: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get integrity scores mapped by jurisdiction"""
    service = DashboardService(db)
    map_data = await service.get_integrity_map(jurisdiction=jurisdiction)
    return map_data


@router.get("/recent-activity")
async def get_recent_activity(
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get recent system activity"""
    service = DashboardService(db)
    activity = await service.get_recent_activity(limit=limit)
    return activity

