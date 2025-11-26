import os
import logging
from typing import Dict, Any
from agentic_doc.parse import parse
from .base_processor import BaseProcessor
from config import Config

logger = logging.getLogger(__name__)

class LandingAIProcessor(BaseProcessor):
    """Processor using LandingAI agentic-doc library."""
    
    def __init__(self):
        landingai_key = Config.get_landingai_api_key()
        if not landingai_key:
            raise ValueError("LANDINGAI_API_KEY not configured. Please configure it in Settings.")
            
        # agentic_doc expects VISION_AGENT_API_KEY
        os.environ["VISION_AGENT_API_KEY"] = landingai_key
            
    def process(self, file_path: str) -> Dict[str, Any]:
        """
        Process a file using agentic_doc.parse.
        
        Args:
            file_path: Path to the file to process
            
        Returns:
            Dict with 'markdown' and 'images' keys
            
        Raises:
            RuntimeError: If processing fails
        """
        try:
            # Use agentic_doc.parse.parse function
            # It returns a list of ParsedDocument objects
            results = parse(file_path)
            
            if not results:
                logger.error("No results returned from LandingAI processing")
                raise RuntimeError("No results returned from processing")
                
            # Extract markdown from the first result
            markdown_content = results[0].markdown
            
            return {
                "markdown": markdown_content,
                "images": []
            }
            
        except Exception as e:
            # SECURITY: Log full error details but only show generic message to user
            logger.error(f"LandingAI processing failed for file {file_path}: {str(e)}", exc_info=True)
            raise RuntimeError("Document processing failed. Please try a different file or contact support.")
