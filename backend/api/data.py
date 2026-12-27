"""
Data ingestion and management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime

from core.database import get_db
from services.data_ingestion import DataIngestionService

router = APIRouter()


class DataSourceRequest(BaseModel):
    """Request model for data source"""
    source_type: str = Field(min_length=1, max_length=50)
    source_url: Optional[str] = None
    source_id: Optional[str] = None
    metadata: Optional[dict] = None
    content: str = Field(min_length=1, max_length=200000)
    title: str = Field(default="Public record", min_length=1, max_length=500)


class DataIngestionResponse(BaseModel):
    """Response model for data ingestion"""
    ingestion_id: str
    status: str
    message: str
    created_at: datetime


@router.post("/ingest", response_model=DataIngestionResponse)
async def ingest_data(
    request: DataSourceRequest,
    db: Session = Depends(get_db)
):
    """Ingest data from a public source"""
    if not request.content.strip():
        raise HTTPException(status_code=422, detail="Content must not be blank")
    try:
        service = DataIngestionService(db)
        ingestion = await service.ingest_source(
            source_type=request.source_type,
            source_url=request.source_url,
            source_id=request.source_id,
            metadata=request.metadata,
            content=request.content,
            title=request.title
        )
        
        
        return DataIngestionResponse(
            ingestion_id=str(ingestion.id),
            status=ingestion.status,
            message="Public record stored locally (URL retained only as provenance)",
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
    source_id: UUID,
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
    """Create a draft FOIA request (not submitted)"""
    service = DataIngestionService(db)
    try:
        foia_request = await service.create_foia_request(
            agency=agency,
            description=description
        )
        return foia_request
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

