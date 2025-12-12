"""Summary model for storing paper summaries."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from ..database import Base


class Summary(Base):
    """Summary model representing summaries of research papers."""
    
    __tablename__ = "summaries"
    
    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id"), nullable=False, index=True)
    short = Column(Text)  # ~100 word summary
    detailed = Column(Text)  # ~500 word summary
    prioritized = Column(Text)  # Query-focused priority summary
    notebooklm_refined = Column(Text)  # NotebookLM validated/refined summary
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationship to paper
    paper = relationship("Paper", back_populates="summaries")
    
    def __repr__(self):
        return f"<Summary(id={self.id}, paper_id={self.paper_id})>"
    
    def to_dict(self):
        """Convert summary to dictionary."""
        return {
            "id": self.id,
            "paper_id": self.paper_id,
            "short": self.short,
            "detailed": self.detailed,
            "prioritized": self.prioritized,
            "notebooklm_refined": self.notebooklm_refined,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

