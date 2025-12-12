"""Service for NotebookLM automation integration."""
import subprocess
import json
import os
from typing import Optional
from pathlib import Path

from ..utils.logging import log_notebooklm_failure


class NotebookLMService:
    """Service wrapper for NotebookLM Playwright automation."""
    
    def __init__(self):
        # Get path to Playwright script
        script_dir = Path(__file__).parent.parent.parent.parent
        self.script_path = script_dir / "playwright" / "notebooklm_automation.js"
    
    def _run_playwright_script(self, command: str, *args) -> str:
        """
        Run Playwright script and return output.
        
        Args:
            command: Command to run (validate, extract, etc.)
            *args: Additional arguments
            
        Returns:
            Script output
        """
        if not self.script_path.exists():
            raise FileNotFoundError(f"Playwright script not found: {self.script_path}")
        
        try:
            cmd = ["node", str(self.script_path), command] + list(args)
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,  # 5 minute timeout
            )
            
            if result.returncode != 0:
                raise RuntimeError(f"Playwright script failed: {result.stderr}")
            
            return result.stdout.strip()
        except subprocess.TimeoutExpired:
            raise RuntimeError("Playwright script timed out")
        except Exception as e:
            log_notebooklm_failure(command, e)
            raise
    
    def validate_summary(self, summary: str, paper_text: str) -> str:
        """
        Validate and refine a summary using NotebookLM.
        
        Args:
            summary: Summary to validate
            paper_text: Full paper text
            
        Returns:
            Refined summary
        """
        try:
            # Escape quotes and newlines for command line
            summary_escaped = json.dumps(summary)
            paper_text_escaped = json.dumps(paper_text)
            
            result = self._run_playwright_script(
                "validate",
                summary_escaped,
                paper_text_escaped,
            )
            
            return result
        except Exception as e:
            log_notebooklm_failure("validate_summary", e)
            # Return original summary if validation fails
            return summary
    
    def improve_summary(self, summary: str, paper_text: str) -> str:
        """
        Improve a summary using NotebookLM.
        Alias for validate_summary.
        
        Args:
            summary: Summary to improve
            paper_text: Full paper text
            
        Returns:
            Improved summary
        """
        return self.validate_summary(summary, paper_text)
    
    def extract_key_points(self, paper_text: str) -> str:
        """
        Extract key points from paper using NotebookLM.
        
        Args:
            paper_text: Full paper text
            
        Returns:
            Key points
        """
        try:
            paper_text_escaped = json.dumps(paper_text)
            result = self._run_playwright_script("extract", paper_text_escaped)
            return result
        except Exception as e:
            log_notebooklm_failure("extract_key_points", e)
            return "Error extracting key points"

