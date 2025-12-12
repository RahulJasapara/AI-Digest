"""Main FastAPI application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .routers import search, summarize, ingest
from .database import engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="AI Digest API",
    description="Research paper retrieval, summarization, and NotebookLM validation",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(search.router, prefix=settings.API_V1_PREFIX, tags=["search"])
app.include_router(summarize.router, prefix=settings.API_V1_PREFIX, tags=["summarize"])
app.include_router(ingest.router, prefix=settings.API_V1_PREFIX, tags=["ingest"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "AI Digest API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}

