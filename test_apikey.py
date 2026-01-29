import logging
import sys
from src.pjj_tax_legal.utils.llm_provider import get_llm

# Configure basic logging to stdout
logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger(__name__)

def test_connection():
    logger.info("Starting API Key test...")
    
    try:
        model = get_llm()
        if not model:
            logger.error("Failed to retrieve LLM model. Check logs for configuration errors.")
            return

        logger.info("Model retrieved successfully. Attempting to generate content...")
        response = model.generate_content("Hello! Are you working?")
        
        if response and response.text:
            logger.info(f"Response received: {response.text}")
            logger.info("SUCCESS: API connection validated.")
        else:
            logger.warning("Response received but was empty or malformed.")
            
    except Exception as e:
        logger.error(f"An error occurred during testing: {e}")

if __name__ == "__main__":
    test_connection()
