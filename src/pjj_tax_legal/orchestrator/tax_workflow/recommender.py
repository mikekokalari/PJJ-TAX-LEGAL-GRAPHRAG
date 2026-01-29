import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from pjj_tax_legal.utils.vertex_connection import ask_vertex

logger = logging.getLogger(__name__)

# --- Define AgentResult Locally (No external dependencies) ---
@dataclass
class AgentResult:
    success: bool
    output: Any
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
# -------------------------------------------------------------

class FileRecommender:
    def __init__(self, *args, **kwargs):
        # Universal Init: Accept any arguments (like memory_path) and ignore them
        self.MAX_RESULTS = 5
        logger.info("STEP 4: FileRecommender Initialized (VERTEX AI VECTOR MODE - FINAL)")

    def generate(self, query: str = "", **kwargs) -> AgentResult:
        """
        Universal Generate: Accepts 'query', 'request', or any other kwarg.
        """
        # 1. Resolve the query
        effective_query = query or kwargs.get('request') or ""
        
        # Note: We currently ignore 'categories' as Vertex Search handles semantic filtering automatically.
        # Future improvement: Add 'filter' to ask_vertex if index supports category metadata.
        
        logger.info(f"--- VERTEX AI SEARCH START ---")
        logger.info(f"Query: {effective_query}")
        
        if not effective_query:
            return AgentResult(success=False, output=[], error="Empty query received")

        try:
            # 2. Call Vertex AI
            response = ask_vertex(effective_query)
            
            # 3. Parse Results
            final_results = []
            if hasattr(response, 'results'):
                logger.info(f"Vertex returned {len(response.results)} raw results.")
                for result in response.results:
                    data = result.document.derived_struct_data
                    
                    # Extract ALL snippets, not just the first one
                    snippets = data.get('snippets', [])
                    combined_content = "\n...\n".join([s.get('snippet', '') for s in snippets])
                    
                    # Fallback if snippets are empty
                    if not combined_content:
                        combined_content = 'No content available'

                    doc = {
                        "filename": data.get('title', 'Untitled Document'),
                        "content": combined_content,
                        "source": data.get('link', '#'),
                        "score": 1.0
                    }
                    final_results.append(doc)
            
            logger.info(f"Parsed {len(final_results)} documents.")

            # 4. Return Result
            return AgentResult(
                success=True,
                output=final_results,
                metadata={
                    "source": "Vertex AI", 
                    "count": len(final_results),
                    "search_method": "Vertex AI Vector Search"
                }
            )

        except Exception as e:
            logger.error(f"Vertex AI Search Failed: {e}", exc_info=True)
            return AgentResult(success=False, output=[], error=str(e))