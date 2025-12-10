"""
Data ingestion and management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from core.database import get_db
from services.data_ingestion import DataIngestionService

router = APIRouter()


class DataSourceRequest(BaseModel):
    """Request model for data source"""
    source_type: str  # foia, doj, court, police, budget, etc.
    source_url: Optional[str] = None
    source_id: Optional[str] = None
    metadata: Optional[dict] = None


class DataIngestionResponse(BaseModel):
    """Response model for data ingestion"""
    ingestion_id: str
    status: str
    message: str
    created_at: datetime


@router.post("/ingest", response_model=DataIngestionResponse)
async def ingest_data(
    request: DataSourceRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Ingest data from a public source"""
    try:
        service = DataIngestionService(db)
        ingestion = await service.ingest_source(
            source_type=request.source_type,
            source_url=request.source_url,
            source_id=request.source_id,
            metadata=request.metadata
        )
        
        # Process in background
        background_tasks.add_task(service.process_ingestion, ingestion.id)
        
        return DataIngestionResponse(
            ingestion_id=str(ingestion.id),
            status="queued",
            message="Data ingestion queued for processing",
            created_at=ingestion.created_at
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sources")
async def list_data_sources(
    source_type: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """List all data sources"""
    service = DataIngestionService(db)
    sources = await service.list_sources(
        source_type=source_type,
        limit=limit,
        offset=offset
    )
    return sources


@router.get("/sources/{source_id}")
async def get_data_source(
    source_id: str,
    db: Session = Depends(get_db)
):
    """Get details of a specific data source"""
    service = DataIngestionService(db)
    source = await service.get_source(source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    return source


@router.post("/foia/request")
async def create_foia_request(
    agency: str,
    description: str,
    db: Session = Depends(get_db)
):
    """Create and submit a FOIA request"""
    service = DataIngestionService(db)
    try:
        foia_request = await service.create_foia_request(
            agency=agency,
            description=description
        )
        return foia_request
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

