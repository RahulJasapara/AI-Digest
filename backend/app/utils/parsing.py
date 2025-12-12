"""Parsing utilities for extracting text from various sources."""
import re
import requests
from typing import Optional
from bs4 import BeautifulSoup
import PyPDF2
from io import BytesIO


def extract_arxiv_id(url_or_id: str) -> Optional[str]:
    """Extract ArXiv ID from URL or ID string."""
    # Pattern for ArXiv IDs: 1234.5678 or cs/1234567 or math.AT/1234567
    patterns = [
        r'arxiv\.org/(?:abs|pdf)/([0-9]+\.[0-9]+(?:v[0-9]+)?)',
        r'arxiv\.org/(?:abs|pdf)/([a-z-]+/[0-9]+(?:v[0-9]+)?)',
        r'^([0-9]+\.[0-9]+(?:v[0-9]+)?)$',
        r'^([a-z-]+/[0-9]+(?:v[0-9]+)?)$',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url_or_id, re.IGNORECASE)
        if match:
            return match.group(1)
    
    return None


def fetch_arxiv_html(arxiv_id: str) -> Optional[str]:
    """Fetch HTML content from ArXiv."""
    url = f"https://arxiv.org/abs/{arxiv_id}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Error fetching ArXiv HTML: {e}")
        return None


def parse_arxiv_html(html: str) -> dict:
    """
    Parse ArXiv HTML to extract paper information.
    
    Returns:
        Dictionary with title, abstract, authors, url
    """
    soup = BeautifulSoup(html, 'html.parser')
    
    # Extract title
    title_elem = soup.find('h1', class_='title')
    title = title_elem.get_text(strip=True).replace('Title:', '').strip() if title_elem else None
    
    # Extract abstract
    abstract_elem = soup.find('blockquote', class_='abstract')
    abstract = abstract_elem.get_text(strip=True).replace('Abstract:', '').strip() if abstract_elem else None
    
    # Extract authors
    authors_elem = soup.find('div', class_='authors')
    authors = []
    if authors_elem:
        author_links = authors_elem.find_all('a')
        authors = [link.get_text(strip=True) for link in author_links]
    
    # Get ArXiv URL
    url = f"https://arxiv.org/abs/{extract_arxiv_id(html) or ''}"
    
    return {
        "title": title,
        "abstract": abstract,
        "authors": authors,
        "url": url,
    }


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """
    Extract text from PDF bytes.
    
    Args:
        pdf_bytes: PDF file as bytes
        
    Returns:
        Extracted text
    """
    text = ""
    try:
        pdf_file = BytesIO(pdf_bytes)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
    except Exception as e:
        print(f"Error extracting PDF text: {e}")
        raise
    
    return text


def extract_text_from_url(url: str) -> Optional[str]:
    """
    Extract text content from a URL (HTML page).
    
    Args:
        url: URL to fetch
        
    Returns:
        Extracted text content
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Get text
        text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
    except Exception as e:
        print(f"Error extracting text from URL: {e}")
        return None

