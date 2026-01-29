import logging
import sys
import os
from src.pjj_tax_legal.agent import Agent

# Configure basic logging to stdout
logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger(__name__)

def test_agent():
    logger.info("Starting Agent integration test...")
    
    try:
        # Initialize Agent
        # Note: We need a valid memory path, but for a simple test it might work with defaults
        agent = Agent()
        
        prompt = "Hello! What is the current tax rate for corporate income in Vietnam? (Keep it very short)"
        
        logger.info(f"Sending prompt to agent: {prompt}")
        response = agent.generate_text(prompt)
        
        if response:
            logger.info(f"Agent response: {response}")
            logger.info("SUCCESS: Agent integration validated.")
        else:
            logger.warning("Agent response was empty.")
            
    except Exception as e:
        logger.error(f"An error occurred during agent testing: {e}", exc_info=True)

if __name__ == "__main__":
    test_agent()
