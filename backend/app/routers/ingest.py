"""Ingestion router for adding papers to the system."""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from ..database import get_db
from ..services.retrieval_service import RetrievalService
from ..utils.parsing import extract_text_from_pdf, extract_arxiv_id
from ..schemas import IngestURLRequest, IngestResponse, PaperResponse

router = APIRouter()


@router.post("/ingest/url", response_model=IngestResponse)
async def ingest_from_url(
    request: IngestURLRequest,
    db: Session = Depends(get_db),
):
    """
    Ingest a paper from a URL.
    
    Args:
        request: IngestURLRequest with url
        
    Returns:
        IngestResponse with paper information
    """
    retrieval_service = RetrievalService(db)
    
    try:
        paper = retrieval_service.ingest_from_url(request.url)
        
        if not paper:
            raise HTTPException(status_code=400, detail="Failed to ingest paper from URL")
        
        return IngestResponse(
            paper=PaperResponse.model_validate(paper),
            message=f"Successfully ingested paper: {paper.title}",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error ingesting paper: {str(e)}")


@router.post("/ingest/arxiv/{arxiv_id}", response_model=IngestResponse)
async def ingest_from_arxiv(
    arxiv_id: str,
    db: Session = Depends(get_db),
):
    """
    Ingest a paper from ArXiv ID.
    
    Args:
        arxiv_id: ArXiv ID (e.g., "2301.12345" or "cs/1234567")
        
    Returns:
        IngestResponse with paper information
    """
    retrieval_service = RetrievalService(db)
    
    try:
        # Extract clean ArXiv ID if URL provided
        clean_id = extract_arxiv_id(arxiv_id) or arxiv_id
        
        paper = retrieval_service.ingest_from_arxiv(clean_id)
        
        if not paper:
            raise HTTPException(status_code=404, detail=f"Paper not found: {arxiv_id}")
        
        return IngestResponse(
            paper=PaperResponse.model_validate(paper),
            message=f"Successfully ingested ArXiv paper: {paper.title}",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error ingesting paper: {str(e)}")


@router.post("/ingest/pdf", response_model=IngestResponse)
async def ingest_from_pdf(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    Ingest a paper from PDF file.
    
    Args:
        file: PDF file upload
        
    Returns:
        IngestResponse with paper information
    """
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    try:
        # Read PDF bytes
        pdf_bytes = await file.read()
        
        # Extract text
        text = extract_text_from_pdf(pdf_bytes)
        
        if not text:
            raise HTTPException(status_code=400, detail="Could not extract text from PDF")
        
        # Clean text
        from ..utils.text_cleaning import clean_paper_text
        cleaned_text = clean_paper_text(text)
        
        # Extract title (first line or first sentence)
        lines = cleaned_text.split('\n')
        title = lines[0][:200] if lines else "Untitled Paper"
        
        # Create paper
        from ..models.paper import Paper
        paper = Paper(
            title=title,
            abstract=cleaned_text[:500] if len(cleaned_text) > 500 else cleaned_text,
            full_text=cleaned_text,
            url=None,
        )
        
        db.add(paper)
        db.commit()
        db.refresh(paper)
        
        return IngestResponse(
            paper=PaperResponse.model_validate(paper),
            message=f"Successfully ingested PDF: {paper.title}",
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error ingesting PDF: {str(e)}")

