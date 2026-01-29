import os
import logging
import google.generativeai as genai
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Load environment variables from .env file
load_dotenv()

class LLMProvider:
    """
    A provider class for Google's Generative AI (Gemini),
    using the API key from environment variables.
    """
    def __init__(self):
        self.api_key = os.getenv('GOOGLE_API_KEY')
        if not self.api_key:
            logger.warning("GOOGLE_API_KEY not found in environment variables. Please check your .env file.")
        
        try:
            genai.configure(api_key=self.api_key)
            # Use 'gemini-flash-latest' which was verified to work
            self.model = genai.GenerativeModel('gemini-flash-latest')
            logger.info("Successfully configured Google Generative AI with model: gemini-flash-latest")
        except Exception as e:
            logger.error(f"Failed to configure Google Generative AI: {e}")
            self.model = None

    def get_llm(self):
        """
        Returns the configured GenerativeModel instance.
        """
        return self.model

# --- Singleton Pattern ---
_llm_provider_instance = None

def get_llm():
    """
    Public function to get a singleton instance of the working Gemini model.
    """
    global _llm_provider_instance
    if _llm_provider_instance is None:
        logger.info("Initializing LLM Provider for the first time...")
        _llm_provider_instance = LLMProvider()
    return _llm_provider_instance.get_llm()