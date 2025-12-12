"""Service for retrieving research papers from various sources."""
import requests
from typing import List, Optional, Dict
from sqlalchemy.orm import Session
from datetime import datetime

from ..models.paper import Paper
from ..utils.parsing import extract_arxiv_id, fetch_arxiv_html, parse_arxiv_html
from ..utils.logging import log_retrieval_time
from ..config import settings
import time


class RetrievalService:
    """Service for retrieving research papers."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def search_papers(self, query: str, limit: int = 10) -> List[Paper]:
        """
        Search for papers using ArXiv API.
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of Paper objects
        """
        start_time = time.time()
        
        # Search ArXiv
        papers = self._search_arxiv(query, limit)
        
        # If we have Semantic Scholar API key, also search there
        if settings.SEMANTIC_SCHOLAR_API_KEY:
            semantic_papers = self._search_semantic_scholar(query, limit)
            # Merge results (avoid duplicates)
            existing_ids = {p.arxiv_id for p in papers if p.arxiv_id}
            for paper in semantic_papers:
                if paper.arxiv_id not in existing_ids:
                    papers.append(paper)
        
        duration = time.time() - start_time
        log_retrieval_time("search", query, duration)
        
        return papers[:limit]
    
    def _search_arxiv(self, query: str, limit: int) -> List[Paper]:
        """Search ArXiv API."""
        try:
            # ArXiv API endpoint
            url = "http://export.arxiv.org/api/query"
            params = {
                "search_query": f"all:{query}",
                "start": 0,
                "max_results": limit,
                "sortBy": "relevance",
                "sortOrder": "descending",
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            # Parse XML response
            import xml.etree.ElementTree as ET
            root = ET.fromstring(response.content)
            
            # Namespace for ArXiv XML
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            
            papers = []
            for entry in root.findall('atom:entry', ns):
                arxiv_id = entry.find('atom:id', ns).text.split('/')[-1] if entry.find('atom:id', ns) is not None else None
                
                # Check if paper already exists in DB
                existing = self.db.query(Paper).filter(Paper.arxiv_id == arxiv_id).first()
                if existing:
                    papers.append(existing)
                    continue
                
                # Extract metadata
                title = entry.find('atom:title', ns).text.strip() if entry.find('atom:title', ns) is not None else ""
                summary = entry.find('atom:summary', ns).text.strip() if entry.find('atom:summary', ns) is not None else ""
                
                # Extract authors
                authors = []
                for author in entry.findall('atom:author', ns):
                    name = author.find('atom:name', ns)
                    if name is not None:
                        authors.append(name.text)
                
                # Create paper object
                paper = Paper(
                    title=title,
                    abstract=summary,
                    authors=authors,
                    url=f"https://arxiv.org/abs/{arxiv_id}",
                    arxiv_id=arxiv_id,
                )
                
                self.db.add(paper)
                papers.append(paper)
            
            self.db.commit()
            return papers
            
        except Exception as e:
            self.db.rollback()
            print(f"Error searching ArXiv: {e}")
            return []
    
    def _search_semantic_scholar(self, query: str, limit: int) -> List[Paper]:
        """Search Semantic Scholar API."""
        try:
            url = "https://api.semanticscholar.org/graph/v1/paper/search"
            headers = {}
            if settings.SEMANTIC_SCHOLAR_API_KEY:
                headers["x-api-key"] = settings.SEMANTIC_SCHOLAR_API_KEY
            
            params = {
                "query": query,
                "limit": limit,
                "fields": "title,abstract,authors,url,arxivId,externalIds",
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            papers = []
            for item in data.get("data", []):
                paper_id = item.get("paperId")
                arxiv_id = item.get("arxivId")
                
                # Check if paper already exists
                existing = None
                if arxiv_id:
                    existing = self.db.query(Paper).filter(Paper.arxiv_id == arxiv_id).first()
                if not existing and paper_id:
                    existing = self.db.query(Paper).filter(Paper.semantic_scholar_id == paper_id).first()
                
                if existing:
                    papers.append(existing)
                    continue
                
                # Extract authors
                authors = []
                for author in item.get("authors", []):
                    name = author.get("name", "")
                    if name:
                        authors.append(name)
                
                # Create paper
                paper = Paper(
                    title=item.get("title", ""),
                    abstract=item.get("abstract", ""),
                    authors=authors,
                    url=item.get("url", ""),
                    arxiv_id=arxiv_id,
                    semantic_scholar_id=paper_id,
                )
                
                self.db.add(paper)
                papers.append(paper)
            
            self.db.commit()
            return papers
            
        except Exception as e:
            self.db.rollback()
            print(f"Error searching Semantic Scholar: {e}")
            return []
    
    def fetch_paper_metadata(self, paper_id: int) -> Optional[Paper]:
        """Fetch paper metadata by ID."""
        return self.db.query(Paper).filter(Paper.id == paper_id).first()
    
    def fetch_full_text(self, paper_id: int) -> Optional[str]:
        """
        Fetch full text of a paper.
        
        Args:
            paper_id: Paper ID
            
        Returns:
            Full text content or None
        """
        paper = self.fetch_paper_metadata(paper_id)
        if not paper:
            return None
        
        # If full_text already exists, return it
        if paper.full_text:
            return paper.full_text
        
        # Try to fetch from ArXiv
        if paper.arxiv_id:
            try:
                # Fetch PDF URL
                pdf_url = f"https://arxiv.org/pdf/{paper.arxiv_id}.pdf"
                response = requests.get(pdf_url, timeout=30)
                response.raise_for_status()
                
                # Extract text from PDF
                from ..utils.parsing import extract_text_from_pdf
                text = extract_text_from_pdf(response.content)
                
                # Clean and store
                from ..utils.text_cleaning import clean_paper_text
                paper.full_text = clean_paper_text(text)
                self.db.commit()
                
                return paper.full_text
            except Exception as e:
                print(f"Error fetching full text from ArXiv: {e}")
        
        return None
    
    def ingest_from_arxiv(self, arxiv_id: str) -> Optional[Paper]:
        """
        Ingest a paper from ArXiv ID.
        
        Args:
            arxiv_id: ArXiv ID (e.g., "2301.12345" or "cs/1234567")
            
        Returns:
            Paper object or None
        """
        # Check if already exists
        existing = self.db.query(Paper).filter(Paper.arxiv_id == arxiv_id).first()
        if existing:
            return existing
        
        # Fetch from ArXiv
        html = fetch_arxiv_html(arxiv_id)
        if not html:
            return None
        
        metadata = parse_arxiv_html(html)
        
        # Create paper
        paper = Paper(
            title=metadata.get("title", ""),
            abstract=metadata.get("abstract", ""),
            authors=metadata.get("authors", []),
            url=metadata.get("url", f"https://arxiv.org/abs/{arxiv_id}"),
            arxiv_id=arxiv_id,
        )
        
        self.db.add(paper)
        self.db.commit()
        self.db.refresh(paper)
        
        return paper
    
    def ingest_from_url(self, url: str) -> Optional[Paper]:
        """
        Ingest a paper from URL.
        
        Args:
            url: URL to paper (ArXiv, Semantic Scholar, etc.)
            
        Returns:
            Paper object or None
        """
        # Try to extract ArXiv ID
        arxiv_id = extract_arxiv_id(url)
        if arxiv_id:
            return self.ingest_from_arxiv(arxiv_id)
        
        # Otherwise, try to extract text from URL
        from ..utils.parsing import extract_text_from_url
        text = extract_text_from_url(url)
        if not text:
            return None
        
        # Create paper from extracted text
        from ..utils.text_cleaning import clean_paper_text
        cleaned_text = clean_paper_text(text)
        
        # Try to extract title (first line or first sentence)
        lines = cleaned_text.split('\n')
        title = lines[0][:200] if lines else "Untitled Paper"
        
        paper = Paper(
            title=title,
            abstract=cleaned_text[:500] if len(cleaned_text) > 500 else cleaned_text,
            full_text=cleaned_text,
            url=url,
        )
        
        self.db.add(paper)
        self.db.commit()
        self.db.refresh(paper)
        
        return paper

