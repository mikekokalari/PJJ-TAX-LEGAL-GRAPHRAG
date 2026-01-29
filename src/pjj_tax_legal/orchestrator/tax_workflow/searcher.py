"""
TaxResponseSearcher - Step 2 Agent (Local File Search)

Searches past approved tax responses from the local file system.
Returns similar cases that might directly answer the current request.

CONSTRAINT BOUNDARIES (CRITICAL):
- Search source: Local file system (`data/tax_legal/past_responses/`)
- File type: Only markdown (.md) files.
- Search logic: Simple case-insensitive keyword matching.
- NO semantic search, NO embeddings.
"""
import os
import re
import time
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

from pjj_tax_legal.agent import Agent
from pjj_tax_legal.orchestrator.base import BaseAgent, AgentResult
from pjj_tax_legal.agent.logging_config import get_logger

logger = get_logger(__name__)


class TaxResponseSearcher(BaseAgent):
    """
    Searches past tax responses from the local file system using keyword matching.
    """
    MAX_RESULTS = 15

    def __init__(self, agent: Agent, memory_path: Path):
        """
        Initialize TaxResponseSearcher for local file search.
        """
        super().__init__(agent, memory_path)
        self.agent = agent
        self.past_responses_path = self.memory_path / "past_responses"
        logger.info("=" * 80)
        logger.info("STEP 2: TaxResponseSearcher Initialized (LOCAL FILE MODE)")
        logger.info(f"  Search Source: Local File System")
        logger.info(f"  Search Scope: {self.past_responses_path}")
        logger.info("=" * 80)

    def _read_file_content(self, file_path: Path) -> str:
        """
        Reads content of a file and strips Jekyll frontmatter.
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                # Use regex to strip frontmatter (---...---)
                content = re.sub(r'^---[\s\S]*?---\n', '', content)
                return content.strip()
        except Exception as e:
            logger.warning(f"Could not read or parse file {file_path}: {e}")
            return ""

    def _read_all_files_in_directories(self, directories: List[Path]) -> List[Dict[str, Any]]:
        """
        Scans directories for .md files and loads their content.
        """
        all_files = []
        for directory in directories:
            if not directory.is_dir():
                logger.warning(f"Directory not found: {directory}")
                continue
            for root, _, files in os.walk(directory):
                for file in files:
                    if file.endswith(".md"):
                        file_path = Path(root) / file
                        content = self._read_file_content(file_path)
                        if content:
                            all_files.append({
                                "filename": file,
                                "full_path": str(file_path),
                                "content": content,
                                "source": "past_responses"
                            })
        return all_files

    def generate(
        self,
        query: str = "",
        categories: Optional[List[str]] = None,
        **kwargs
    ) -> AgentResult:
        """
        Search past tax responses using simple keyword matching.
        Accepts 'query' or 'request' (via kwargs).
        """
        logger.info("=== TaxResponseSearcher.generate() STARTED (LOCAL FILE MODE) ===")
        start_time = time.time()
        
        # Resolve query/request alias
        effective_query = query or kwargs.get('request') or ""

        search_dirs = [self.past_responses_path]
        logger.info(f"Scanning directories: {search_dirs}")
        
        all_past_responses = self._read_all_files_in_directories(search_dirs)
        logger.info(f"Found {len(all_past_responses)} total past responses to search.")

        if not effective_query:
            return AgentResult(success=True, output=[], metadata={"total_found": 0, "search_time_ms": 0})

        keywords = effective_query.lower().split()
        
        # Simple keyword matching
        matching_responses = []
        for response in all_past_responses:
            content_lower = response["content"].lower()
            filename_lower = response["filename"].lower()
            
            # Match if any keyword is in content or filename
            if any(keyword in content_lower for keyword in keywords) or \
               any(keyword in filename_lower for keyword in keywords):
                # Add a summary for display
                response["summary"] = response["content"][:250] + "..." if len(response["content"]) > 250 else response["content"]
                matching_responses.append(response)
        
        search_time_ms = (time.time() - start_time) * 1000
        logger.info(f"Found {len(matching_responses)} matching responses in {search_time_ms:.1f}ms.")
        
        # Limit results
        final_results = matching_responses[:self.MAX_RESULTS]

        return AgentResult(
            success=True,
            output=final_results,
            metadata={
                "total_found": len(final_results),
                "search_time_ms": int(search_time_ms),
                "search_scope": "past_responses",
                "search_method": "Local Keyword Match",
                "files_scanned": len(all_past_responses),
            },
            timestamp=datetime.now().isoformat(),
            error=""
        )
