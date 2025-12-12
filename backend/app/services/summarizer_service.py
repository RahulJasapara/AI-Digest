"""Service for summarizing research papers using local LLM (Ollama)."""
import httpx
from typing import Optional
from sqlalchemy.orm import Session

from ..config import settings
from ..utils.logging import log_summarization_error
from ..utils.text_cleaning import clean_paper_text


class SummarizerService:
    """Service for generating paper summaries using Ollama."""
    
    def __init__(self, db: Session):
        self.db = db
        self.ollama_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_MODEL
    
    def _call_ollama(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Call Ollama API for text generation.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            
        Returns:
            Generated text
        """
        try:
            url = f"{self.ollama_url}/api/generate"
            
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "system": system_prompt,
                "stream": False,
            }
            
            with httpx.Client(timeout=120.0) as client:
                response = client.post(url, json=payload)
                response.raise_for_status()
                data = response.json()
                return data.get("response", "").strip()
        except Exception as e:
            print(f"Error calling Ollama: {e}")
            raise
    
    def short_summary(self, text: str) -> str:
        """
        Generate a short summary (~100 words).
        
        Args:
            text: Paper text to summarize
            
        Returns:
            Short summary
        """
        if not text:
            return ""
        
        # Clean text
        cleaned = clean_paper_text(text)
        
        # Truncate if too long (to avoid token limits)
        max_chars = 8000
        if len(cleaned) > max_chars:
            cleaned = cleaned[:max_chars] + "..."
        
        system_prompt = "You are an expert at summarizing research papers concisely."
        prompt = f"""Summarize the following research paper in approximately 100 words. Focus on the main contributions, methodology, and key findings.

Paper text:
{cleaned}

Summary:"""
        
        try:
            return self._call_ollama(prompt, system_prompt)
        except Exception as e:
            log_summarization_error(None, e)
            return f"Error generating summary: {str(e)}"
    
    def detailed_summary(self, text: str) -> str:
        """
        Generate a detailed summary (~500 words).
        
        Args:
            text: Paper text to summarize
            
        Returns:
            Detailed summary
        """
        if not text:
            return ""
        
        cleaned = clean_paper_text(text)
        
        max_chars = 12000
        if len(cleaned) > max_chars:
            cleaned = cleaned[:max_chars] + "..."
        
        system_prompt = "You are an expert at summarizing research papers in detail."
        prompt = f"""Summarize the following research paper in approximately 500 words. Include:
1. Main research question/problem
2. Methodology/approach
3. Key findings and results
4. Limitations and future work

Paper text:
{cleaned}

Summary:"""
        
        try:
            return self._call_ollama(prompt, system_prompt)
        except Exception as e:
            log_summarization_error(None, e)
            return f"Error generating summary: {str(e)}"
    
    def priority_summary(self, text: str, query: str) -> str:
        """
        Generate a query-focused priority summary.
        
        Args:
            text: Paper text to summarize
            query: User query to focus on
            
        Returns:
            Priority summary focused on the query
        """
        if not text:
            return ""
        
        cleaned = clean_paper_text(text)
        
        max_chars = 10000
        if len(cleaned) > max_chars:
            cleaned = cleaned[:max_chars] + "..."
        
        system_prompt = "You are an expert at extracting query-relevant information from research papers."
        prompt = f"""Given the user's query: "{query}"

Extract and summarize the most relevant information from this research paper that directly addresses the query. Focus on:
- How the paper relates to the query
- Specific findings or methods relevant to the query
- Key insights that answer the query

Paper text:
{cleaned}

Query-focused summary:"""
        
        try:
            return self._call_ollama(prompt, system_prompt)
        except Exception as e:
            log_summarization_error(None, e)
            return f"Error generating priority summary: {str(e)}"
    
    def bullet_point_summary(self, text: str) -> str:
        """
        Generate a bullet-point summary.
        
        Args:
            text: Paper text to summarize
            
        Returns:
            Bullet-point summary
        """
        if not text:
            return ""
        
        cleaned = clean_paper_text(text)
        
        max_chars = 8000
        if len(cleaned) > max_chars:
            cleaned = cleaned[:max_chars] + "..."
        
        system_prompt = "You are an expert at creating structured bullet-point summaries of research papers."
        prompt = f"""Create a bullet-point summary of the following research paper. Use clear, concise bullet points covering:
- Main contribution
- Methodology
- Key findings
- Limitations

Paper text:
{cleaned}

Bullet-point summary:"""
        
        try:
            return self._call_ollama(prompt, system_prompt)
        except Exception as e:
            log_summarization_error(None, e)
            return f"Error generating bullet-point summary: {str(e)}"

