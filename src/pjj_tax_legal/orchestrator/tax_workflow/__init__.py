"""
Tax/Legal Workflow Module - Project Jupiter Phase 2

Specialized agents for tax advice workflow using Hybrid Search + Gemini:
- RequestCategorizer: Classify tax requests into domains using keyword + Gemini
- TaxResponseSearcher: Hybrid search (deterministic file I/O + Gemini keyword extraction)
- FileRecommender: Hybrid search of tax database documents
- TaxResponseCompiler: Synthesize KPMG-format responses using Gemini
- CitationTracker: Embed and track citations using Gemini
(DocumentVerifier removed - human does manual verification)

LLM BACKEND: Google Gemini (gemini-pro-latest) via Vertex AI
- All LLM calls route through Agent class which uses Gemini
- Hybrid search combines deterministic file I/O with Gemini semantic understanding
- Streaming enabled for large outputs
"""

__version__ = "1.0.0"

# Updated imports to use new file names
from .planner import RequestCategorizer
from .searcher import TaxResponseSearcher
from .recommender import FileRecommender
from .compiler import TaxResponseCompiler
from .tracker import CitationTracker
from .orchestrator import TaxOrchestrator

__all__ = [
    "RequestCategorizer",
    "TaxResponseSearcher",
    "FileRecommender",
    "TaxResponseCompiler",
    "CitationTracker",
    "TaxOrchestrator"
]
