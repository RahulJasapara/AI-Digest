"""Search router for paper retrieval and ranking."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..services.retrieval_service import RetrievalService
from ..services.ranking_service import RankingService
from ..schemas import SearchResponse, PaperWithScore

router = APIRouter()


@router.get("/search", response_model=SearchResponse)
async def search_papers(
    query: str = Query(..., description="Search query"),
    limit: int = Query(10, ge=1, le=50, description="Maximum number of results"),
    db: Session = Depends(get_db),
):
    """
    Search for research papers and rank them by semantic similarity.
    
    Args:
        query: Search query
        limit: Maximum number of results
        
    Returns:
        SearchResponse with ranked papers
    """
    # Retrieve papers
    retrieval_service = RetrievalService(db)
    papers = retrieval_service.search_papers(query, limit=limit * 2)  # Get more for ranking
    
    # Rank papers
    ranking_service = RankingService(db)
    ranked_papers = ranking_service.rank_papers(query, papers, top_k=limit)
    
    # Re-rank with keyword boost
    final_ranked = ranking_service.rerank_with_keywords(query, ranked_papers)
    
    # Convert to response format
    papers_with_scores = [
        PaperWithScore(
            id=paper.id,
            title=paper.title,
            abstract=paper.abstract,
            authors=paper.authors or [],
            url=paper.url,
            arxiv_id=paper.arxiv_id,
            semantic_scholar_id=paper.semantic_scholar_id,
            created_at=paper.created_at,
            score=score,
        )
        for paper, score in final_ranked
    ]
    
    return SearchResponse(
        papers=papers_with_scores,
        total=len(papers_with_scores),
        query=query,
    )

