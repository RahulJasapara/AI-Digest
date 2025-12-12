"""Structured logging utilities."""
import logging
import sys
from datetime import datetime
from typing import Optional

from ..config import settings


def setup_logging(level: Optional[str] = None):
    """Setup structured logging."""
    log_level = level or ("DEBUG" if settings.DEBUG else "INFO")
    
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
        ],
    )


def log_retrieval_time(service: str, query: str, duration: float):
    """Log retrieval operation timing."""
    logger = logging.getLogger("retrieval")
    logger.info(
        f"Retrieval completed - service={service}, query={query[:50]}, duration={duration:.2f}s"
    )


def log_summarization_error(paper_id: Optional[int], error: Exception):
    """Log summarization errors."""
    logger = logging.getLogger("summarization")
    logger.error(
        f"Summarization failed - paper_id={paper_id}, error={str(error)}",
        exc_info=True,
    )


def log_notebooklm_failure(operation: str, error: Exception):
    """Log NotebookLM automation failures."""
    logger = logging.getLogger("notebooklm")
    logger.error(
        f"NotebookLM operation failed - operation={operation}, error={str(error)}",
        exc_info=True,
    )


# Initialize logging on import
setup_logging()

