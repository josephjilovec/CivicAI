"""
Data ingestion service
"""
import asyncio
import httpx
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional, Dict, List
import logging

from models.data_models import DataSource, Document
from data_ingestion.foia_handler import FOIAHandler
from data_ingestion.parsers import DocumentParser

logger = logging.getLogger(__name__)


class DataIngestionService:
    """Service for ingesting public data"""
    
    def __init__(self, db: Session):
        self.db = db
        self.foia_handler = FOIAHandler()
        self.parser = DocumentParser()
    
    async def ingest_source(
        self,
        source_type: str,
        source_url: Optional[str] = None,
        source_id: Optional[str] = None,
        metadata: Optional[Dict] = None,
        content: str = "",
        title: str = "Public record"
    ) -> DataSource:
        """Create a data source record"""
        data_source = DataSource(
            source_type=source_type,
            source_url=source_url,
            source_id=source_id,
            record_metadata=metadata or {},
            status="completed"
        )
        if not content.strip():
            raise ValueError("Provide record text; fetching external URLs is disabled.")
        self.db.add(data_source)
        self.db.flush()
        self.db.add(Document(data_source_id=data_source.id, title=title, content=content, document_type=source_type, record_metadata=metadata or {}))
        self.db.commit()
        self.db.refresh(data_source)
        return data_source
    
    async def list_sources(
        self,
        source_type: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict]:
        """List data sources"""
        query = self.db.query(DataSource)
        if source_type:
            query = query.filter(DataSource.source_type == source_type)
        
        sources = query.offset(offset).limit(limit).all()
        return [
            {
                "id": str(s.id),
                "source_type": s.source_type,
                "source_url": s.source_url,
                "status": s.status,
                "created_at": s.created_at.isoformat()
            }
            for s in sources
        ]
    
    async def get_source(self, source_id: str) -> Optional[Dict]:
        """Get a specific data source"""
        source = self.db.query(DataSource).filter(DataSource.id == source_id).first()
        if not source:
            return None
        
        return {
            "id": str(source.id),
            "source_type": source.source_type,
            "source_url": source.source_url,
            "source_id": source.source_id,
            "metadata": source.record_metadata,
            "status": source.status,
            "created_at": source.created_at.isoformat(),
            "updated_at": source.updated_at.isoformat()
        }
    
    async def create_foia_request(self, agency: str, description: str) -> Dict:
        """Create and submit a FOIA request"""
        request = await self.foia_handler.create_request(agency, description)
        return request

