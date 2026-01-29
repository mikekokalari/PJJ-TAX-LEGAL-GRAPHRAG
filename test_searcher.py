import logging
import sys
from pathlib import Path
from src.pjj_tax_legal.orchestrator.tax_workflow.searcher import TaxResponseSearcher

# Configure basic logging to stdout
logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger(__name__)

def test_searcher():
    logger.info("Starting TaxResponseSearcher integration test...")
    
    # Setup paths (pointing to the data directory in the project)
    project_root = Path(__file__).resolve().parent
    data_path = project_root / "data" / "tax_legal"
    
    try:
        # Initialize searcher
        # Note: We pass None for agent as TaxResponseSearcher uses local keyword matching, 
        # though it accepts an agent in __init__ for base class consistency.
        searcher = TaxResponseSearcher(agent=None, memory_path=data_path)
        
        # Test 1: Standard 'query' positional/keyword argument
        logger.info("--- Test 1: Using 'query' argument ---")
        result1 = searcher.generate(query="Vingroup export tax")
        if result1.success:
            logger.info(f"SUCCESS: Found {len(result1.output)} results for 'Vingroup export tax'")
        else:
            logger.error(f"FAILED: {result1.error}")

        # Test 2: Using 'request' keyword argument (the fix for TypeError)
        logger.info("--- Test 2: Using 'request' keyword argument alias ---")
        result2 = searcher.generate(request="software VAT")
        if result2.success:
            logger.info(f"SUCCESS: Found {len(result2.output)} results for 'software VAT'")
            logger.info("Verification: 'request' keyword argument was handled correctly.")
        else:
            logger.error(f"FAILED: {result2.error}")
            
    except TypeError as e:
        logger.error(f"CRITICAL: TypeError encountered! The fix failed: {e}")
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}", exc_info=True)

if __name__ == "__main__":
    test_searcher()
