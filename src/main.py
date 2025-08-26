import asyncio
import logging
from src.config import settings
from src.service import AutoAIService
from src.utils import setup_logging

# Setup logging
logger = setup_logging()

async def run_examples():
    """Run example API calls to test the service."""
    try:
        service = AutoAIService()

        # Text-only example (Mistral)
        logger.info("--- Text-only example (Mistral) ---")
        text_result = service.generate("Write a short poem about the ocean.")
        logger.info(f"Text result: {text_result[:100]}...")

        # Multimodal example (Gemini) - would need actual image files
        logger.info("--- Multimodal example (Gemini) ---")
        logger.info("Note: Multimodal examples require actual image files")
        
        # Recipe generation example
        logger.info("--- Recipe generation example ---")
        recipe_result = service.generate_recipe_with_image("chicken, rice, broccoli")
        logger.info(f"Recipe result type: {recipe_result.get('type')}")
        
        # Travel plan example
        logger.info("--- Travel plan example ---")
        travel_result = service.generate_travel_plan("3 days in Paris")
        logger.info(f"Travel plan generated: {len(travel_result)} characters")
        
    except Exception as e:
        logger.error(f"Error running examples: {e}")

def main():
    """Main entry point."""
    logger.info(f"Starting AutoAI Backend v{settings.api_version}")
    
    try:
        # Run examples if this is the main module
        asyncio.run(run_examples())
        logger.info("Examples completed successfully")
    except KeyboardInterrupt:
        logger.info("Examples interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")

if __name__ == "__main__":
    main()
