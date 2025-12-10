"""
Document parsers for different data sources
"""
from bs4 import BeautifulSoup
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class DocumentParser:
    """Parser for various document types"""
    
    async def parse(self, content: str, source_type: str = "generic") -> List[Dict]:
        """Parse content based on source type"""
        if source_type == "doj":
            return await self._parse_doj(content)
        elif source_type == "court":
            return await self._parse_court(content)
        elif source_type == "police":
            return await self._parse_police(content)
        elif source_type == "budget":
            return await self._parse_budget(content)
        else:
            return await self._parse_generic(content)
    
    async def _parse_doj(self, content: str) -> List[Dict]:
        """Parse DOJ reports"""
        soup = BeautifulSoup(content, 'html.parser')
        documents = []
        
        # Extract report sections
        sections = soup.find_all(['section', 'div'], class_=lambda x: x and 'report' in x.lower())
        
        for section in sections:
            title = section.find(['h1', 'h2', 'h3'])
            text = section.get_text()
            
            documents.append({
                "title": title.get_text() if title else "DOJ Report Section",
                "content": text,
                "type": "doj_report",
                "metadata": {"source": "doj"}
            })
        
        return documents if documents else [{"title": "DOJ Document", "content": content, "type": "doj_report", "metadata": {}}]
    
    async def _parse_court(self, content: str) -> List[Dict]:
        """Parse court documents"""
        soup = BeautifulSoup(content, 'html.parser')
        
        # Extract docket information
        docket_info = {}
        docket_elements = soup.find_all(['span', 'div'], class_=lambda x: x and 'docket' in x.lower() if x else False)
        
        for elem in docket_elements:
            text = elem.get_text()
            if ':' in text:
                key, value = text.split(':', 1)
                docket_info[key.strip()] = value.strip()
        
        return [{
            "title": "Court Document",
            "content": soup.get_text(),
            "type": "court_docket",
            "metadata": {"source": "court", "docket_info": docket_info}
        }]
    
    async def _parse_police(self, content: str) -> List[Dict]:
        """Parse police reports"""
        soup = BeautifulSoup(content, 'html.parser')
        
        return [{
            "title": "Police Report",
            "content": soup.get_text(),
            "type": "police_report",
            "metadata": {"source": "police"}
        }]
    
    async def _parse_budget(self, content: str) -> List[Dict]:
        """Parse budget data"""
        soup = BeautifulSoup(content, 'html.parser')
        
        # Try to extract table data
        tables = soup.find_all('table')
        budget_items = []
        
        for table in tables:
            rows = table.find_all('tr')
            for row in rows:
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 2:
                    budget_items.append({
                        "item": cells[0].get_text().strip(),
                        "amount": cells[1].get_text().strip()
                    })
        
        return [{
            "title": "Budget Document",
            "content": soup.get_text(),
            "type": "budget",
            "metadata": {"source": "budget", "items": budget_items}
        }]
    
    async def _parse_generic(self, content: str) -> List[Dict]:
        """Parse generic content"""
        return [{
            "title": "Document",
            "content": content[:10000],  # Limit content size
            "type": "generic",
            "metadata": {}
        }]

