"""Paper model for storing research papers."""
from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy import Float
from sqlalchemy.orm import relationship

from ..database import Base


class Paper(Base):
    """Paper model representing a research paper."""
    
    __tablename__ = "papers"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    abstract = Column(Text)
    authors = Column(JSON, default=list)  # List of author names
    url = Column(String)  # ArXiv or Semantic Scholar URL
    arxiv_id = Column(String, index=True, unique=True, nullable=True)
    semantic_scholar_id = Column(String, index=True, unique=True, nullable=True)
    full_text = Column(Text)  # Full paper text
    embedding = Column(ARRAY(Float))  # Vector embedding for semantic search
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationship to summaries
    summaries = relationship("Summary", back_populates="paper", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Paper(id={self.id}, title='{self.title[:50]}...')>"
    
    def to_dict(self):
        """Convert paper to dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "abstract": self.abstract,
            "authors": self.authors,
            "url": self.url,
            "arxiv_id": self.arxiv_id,
            "semantic_scholar_id": self.semantic_scholar_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

