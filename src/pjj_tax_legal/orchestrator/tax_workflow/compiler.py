import logging
from dataclasses import dataclass, field
from typing import Optional, Any, Dict, List
from pjj_tax_legal.utils.llm_provider import get_llm

logger = logging.getLogger(__name__)

# --- Define AgentResult Locally ---
@dataclass
class AgentResult:
    success: bool
    output: Any
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
# ----------------------------------

class TaxResponseCompiler:
    def __init__(self, agent=None, memory_path=None):
        self.model = get_llm()
        logger.info("STEP 5: TaxResponseCompiler Initialized (GEMINI MODE)")

    def generate(self, query: str = "", context: list = None, **kwargs) -> AgentResult:
        """
        Main entry point called by Orchestrator.
        Renamed from 'compile' to 'generate' to fix AttributeError.
        Accepts 'query' and 'context' (or 'context_documents').
        """
        # 1. Argument Cleanup
        # Orchestrator might pass 'request' instead of 'query', or 'context_documents' instead of 'context'
        effective_query = query or kwargs.get('request') or ""
        effective_context = context or kwargs.get('context_documents') or []
        
        logger.info(f"--- GEMINI GENERATION START ---")
        
        # 2. Prepare Context Text
        safe_docs = []
        for d in effective_context:
            if isinstance(d, dict):
                safe_docs.append(f"Doc: {d.get('filename', 'Unknown')}\nContent: {d.get('content', '')}")
            else:
                safe_docs.append(str(d))
        
        context_text = "\n\n".join(safe_docs)
        
        prompt = f"""
        You are a Senior Tax Consultant at KPMG Vietnam.
        Based ONLY on the following context, answer the user's question professionally.
        
        USER QUESTION: {effective_query}
        
        CONTEXT DOCUMENTS:
        {context_text}
        
        INSTRUCTIONS:
        - Cite specific regulations (Circulars, Decrees) from the context.
        - Be concise and authoritative.
        - If the answer is not in the context, state that clearly.
        """

        try:
            # 3. Call Gemini
            response = self.model.generate_content(prompt)
            
            # 4. Extract Text
            final_text = response.text if hasattr(response, 'text') else str(response)
            
            logger.info("Gemini response generated successfully.")

            return AgentResult(
                success=True,
                output=final_text,
                metadata={"source": "Gemini 1.5 Pro"}
            )

        except Exception as e:
            logger.error(f"Gemini Generation Failed: {e}", exc_info=True)
            return AgentResult(success=False, output="Error generating response.", error=str(e))