"""Text cleaning utilities for paper processing."""
import re
from typing import Optional


def remove_references(text: str) -> str:
    """Remove references section from paper text."""
    # Common reference section patterns
    patterns = [
        r'References\s*\n.*',
        r'REFERENCES\s*\n.*',
        r'Bibliography\s*\n.*',
        r'BIBLIOGRAPHY\s*\n.*',
        r'Works Cited\s*\n.*',
    ]
    
    for pattern in patterns:
        text = re.sub(pattern, '', text, flags=re.DOTALL | re.IGNORECASE)
    
    return text.strip()


def fix_paragraphs(text: str) -> str:
    """Fix broken paragraphs and normalize whitespace."""
    # Replace multiple newlines with double newline (paragraph break)
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Replace single newlines in the middle of sentences with space
    # (This is a simple heuristic - may need refinement)
    text = re.sub(r'([a-z])\n([a-z])', r'\1 \2', text)
    
    # Normalize spaces
    text = re.sub(r' +', ' ', text)
    
    return text.strip()


def sanitize_whitespace(text: str) -> str:
    """Sanitize and normalize whitespace."""
    # Remove leading/trailing whitespace from each line
    lines = [line.strip() for line in text.split('\n')]
    
    # Remove empty lines at start and end
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    
    # Join lines
    text = '\n'.join(lines)
    
    # Normalize multiple spaces to single space
    text = re.sub(r' +', ' ', text)
    
    # Normalize multiple newlines to double newline
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip()


def clean_paper_text(text: str) -> str:
    """Complete text cleaning pipeline for paper text."""
    if not text:
        return ""
    
    # Remove references
    text = remove_references(text)
    
    # Fix paragraphs
    text = fix_paragraphs(text)
    
    # Sanitize whitespace
    text = sanitize_whitespace(text)
    
    return text

