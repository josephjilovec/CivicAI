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
        metadata: Optional[Dict] = None
    ) -> DataSource:
        """Create a data source record"""
        data_source = DataSource(
            source_type=source_type,
            source_url=source_url,
            source_id=source_id,
            metadata=metadata or {},
            status="pending"
        )
        self.db.add(data_source)
        self.db.commit()
        self.db.refresh(data_source)
        return data_source
    
    async def process_ingestion(self, source_id: str):
        """Process a data source ingestion"""
        try:
            source = self.db.query(DataSource).filter(DataSource.id == source_id).first()
            if not source:
                logger.error(f"Source {source_id} not found")
                return
            
            source.status = "processing"
            self.db.commit()
            
            # Fetch data based on source type
            if source.source_type == "foia":
                documents = await self._process_foia(source)
            elif source.source_type == "doj":
                documents = await self._process_doj(source)
            elif source.source_type == "court":
                documents = await self._process_court(source)
            elif source.source_type == "police":
                documents = await self._process_police(source)
            elif source.source_type == "budget":
                documents = await self._process_budget(source)
            else:
                documents = await self._process_generic(source)
            
            # Save documents
            for doc_data in documents:
                document = Document(
                    data_source_id=source.id,
                    title=doc_data.get("title"),
                    content=doc_data.get("content"),
                    document_type=doc_data.get("type"),
                    metadata=doc_data.get("metadata", {})
                )
                self.db.add(document)
            
            source.status = "completed"
            self.db.commit()
            logger.info(f"Processed {len(documents)} documents from source {source_id}")
            
        except Exception as e:
            logger.error(f"Error processing ingestion {source_id}: {e}")
            source.status = "failed"
            self.db.commit()
    
    async def _process_foia(self, source: DataSource) -> List[Dict]:
        """Process FOIA request"""
        # Implementation for FOIA processing
        return []
    
    async def _process_doj(self, source: DataSource) -> List[Dict]:
        """Process DOJ reports"""
        documents = []
        if source.source_url:
            async with httpx.AsyncClient() as client:
                try:
                    response = await client.get(source.source_url)
                    if response.status_code == 200:
                        parsed = await self.parser.parse(response.text, source_type="doj")
                        documents.extend(parsed)
                except Exception as e:
                    logger.error(f"Error fetching DOJ data: {e}")
        return documents
    
    async def _process_court(self, source: DataSource) -> List[Dict]:
        """Process court data"""
        documents = []
        if source.source_url:
            async with httpx.AsyncClient() as client:
                try:
                    response = await client.get(source.source_url)
                    if response.status_code == 200:
                        parsed = await self.parser.parse(response.text, source_type="court")
                        documents.extend(parsed)
                except Exception as e:
                    logger.error(f"Error fetching court data: {e}")
        return documents
    
    async def _process_police(self, source: DataSource) -> List[Dict]:
        """Process police reports"""
        documents = []
        if source.source_url:
            async with httpx.AsyncClient() as client:
                try:
                    response = await client.get(source.source_url)
                    if response.status_code == 200:
                        parsed = await self.parser.parse(response.text, source_type="police")
                        documents.extend(parsed)
                except Exception as e:
                    logger.error(f"Error fetching police data: {e}")
        return documents
    
    async def _process_budget(self, source: DataSource) -> List[Dict]:
        """Process budget data"""
        documents = []
        if source.source_url:
            async with httpx.AsyncClient() as client:
                try:
                    response = await client.get(source.source_url)
                    if response.status_code == 200:
                        parsed = await self.parser.parse(response.text, source_type="budget")
                        documents.extend(parsed)
                except Exception as e:
                    logger.error(f"Error fetching budget data: {e}")
        return documents
    
    async def _process_generic(self, source: DataSource) -> List[Dict]:
        """Process generic data source"""
        documents = []
        if source.source_url:
            async with httpx.AsyncClient() as client:
                try:
                    response = await client.get(source.source_url)
                    if response.status_code == 200:
                        parsed = await self.parser.parse(response.text)
                        documents.extend(parsed)
                except Exception as e:
                    logger.error(f"Error fetching generic data: {e}")
        return documents
    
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
            "metadata": source.metadata,
            "status": source.status,
            "created_at": source.created_at.isoformat(),
            "updated_at": source.updated_at.isoformat()
        }
    
    async def create_foia_request(self, agency: str, description: str) -> Dict:
        """Create and submit a FOIA request"""
        request = await self.foia_handler.create_request(agency, description)
        return request

