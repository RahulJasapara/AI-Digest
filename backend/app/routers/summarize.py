"""Summarization router."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..services.summarizer_service import SummarizerService
from ..services.retrieval_service import RetrievalService
from ..services.notebooklm_service import NotebookLMService
from ..models.summary import Summary
from ..schemas import SummaryCreate, SummaryResponse

router = APIRouter()


@router.post("/summarize", response_model=SummaryResponse)
async def summarize_paper(
    request: SummaryCreate,
    db: Session = Depends(get_db),
):
    """
    Generate summaries for a paper.
    
    Args:
        request: SummaryCreate with either paper_id or text
        
    Returns:
        SummaryResponse with all summary types
    """
    summarizer_service = SummarizerService(db)
    retrieval_service = RetrievalService(db)
    notebooklm_service = NotebookLMService()
    
    # Get paper text
    paper_text = None
    paper_id = None
    
    if request.paper_id:
        paper = retrieval_service.fetch_paper_metadata(request.paper_id)
        if not paper:
            raise HTTPException(status_code=404, detail="Paper not found")
        
        paper_id = paper.id
        paper_text = paper.full_text or paper.abstract or ""
        
        if not paper_text:
            # Try to fetch full text
            paper_text = retrieval_service.fetch_full_text(paper_id) or ""
    elif request.text:
        paper_text = request.text
    else:
        raise HTTPException(status_code=400, detail="Either paper_id or text must be provided")
    
    if not paper_text:
        raise HTTPException(status_code=400, detail="No text available to summarize")
    
    # Generate summaries
    short_summary = summarizer_service.short_summary(paper_text)
    detailed_summary = summarizer_service.detailed_summary(paper_text)
    
    # Priority summary (if query provided, otherwise use general)
    prioritized = None
    if hasattr(request, 'query') and request.query:
        prioritized = summarizer_service.priority_summary(paper_text, request.query)
    else:
        prioritized = detailed_summary  # Fallback to detailed
    
    # NotebookLM refinement (optional, can be slow)
    notebooklm_refined = None
    try:
        notebooklm_refined = notebooklm_service.validate_summary(detailed_summary, paper_text)
    except Exception as e:
        print(f"NotebookLM validation failed: {e}")
        notebooklm_refined = None
    
    # Save summary to database if paper_id exists
    if paper_id:
        # Check if summary already exists
        existing_summary = db.query(Summary).filter(Summary.paper_id == paper_id).first()
        
        if existing_summary:
            # Update existing summary
            existing_summary.short = short_summary
            existing_summary.detailed = detailed_summary
            existing_summary.prioritized = prioritized
            existing_summary.notebooklm_refined = notebooklm_refined
            db.commit()
            db.refresh(existing_summary)
            return SummaryResponse.model_validate(existing_summary)
        else:
            # Create new summary
            summary = Summary(
                paper_id=paper_id,
                short=short_summary,
                detailed=detailed_summary,
                prioritized=prioritized,
                notebooklm_refined=notebooklm_refined,
            )
            db.add(summary)
            db.commit()
            db.refresh(summary)
            return SummaryResponse.model_validate(summary)
    else:
        # Return summary without saving (no paper_id)
        return SummaryResponse(
            id=0,
            paper_id=0,
            short=short_summary,
            detailed=detailed_summary,
            prioritized=prioritized,
            notebooklm_refined=notebooklm_refined,
            created_at=None,
        )

