"""Pydantic schemas for request/response validation."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, HttpUrl


class PaperBase(BaseModel):
    """Base paper schema."""
    title: str
    abstract: Optional[str] = None
    authors: List[str] = []
    url: Optional[str] = None
    arxiv_id: Optional[str] = None
    semantic_scholar_id: Optional[str] = None


class PaperCreate(PaperBase):
    """Schema for creating a paper."""
    full_text: Optional[str] = None


class PaperResponse(PaperBase):
    """Schema for paper response."""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class PaperWithScore(PaperResponse):
    """Paper with ranking score."""
    score: float


class SummaryBase(BaseModel):
    """Base summary schema."""
    short: Optional[str] = None
    detailed: Optional[str] = None
    prioritized: Optional[str] = None
    notebooklm_refined: Optional[str] = None


class SummaryCreate(BaseModel):
    """Schema for creating a summary."""
    paper_id: Optional[int] = None
    text: Optional[str] = None  # Alternative to paper_id


class SummaryResponse(SummaryBase):
    """Schema for summary response."""
    id: int
    paper_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class SearchResponse(BaseModel):
    """Schema for search response."""
    papers: List[PaperWithScore]
    total: int
    query: str


class IngestURLRequest(BaseModel):
    """Schema for URL ingestion."""
    url: str


class IngestResponse(BaseModel):
    """Schema for ingestion response."""
    paper: PaperResponse
    message: str

