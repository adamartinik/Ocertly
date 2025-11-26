import io
import os
import logging
from typing import Dict, Any, List
from google.cloud import vision
import fitz  # PyMuPDF
from .base_processor import BaseProcessor

logger = logging.getLogger(__name__)

class GoogleVisionProcessor(BaseProcessor):
    """Processor using Google Cloud Vision API."""
    
    def __init__(self):
        # Set Google credentials from config
        from config import Config
        google_creds_path = Config.get_google_credentials_path()
        if not google_creds_path:
            raise ValueError("Google Cloud Vision credentials not configured. Please configure them in Settings.")
        
        # Set environment variable for Google Cloud client
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = google_creds_path
        
        # Google Cloud client library automatically looks for GOOGLE_APPLICATION_CREDENTIALS
        try:
            self.client = vision.ImageAnnotatorClient()
        except Exception as e:
            # SECURITY: Log full error but show generic message
            logger.error(f"Failed to initialize Google Vision client: {e}", exc_info=True)
            raise RuntimeError("Failed to initialize Google Vision API. Please check your credentials.")

    def process(self, file_path: str) -> Dict[str, Any]:
        """
        Process a document file using Google Cloud Vision.
        Handles PDFs by converting pages to images.
        
        Args:
            file_path: Path to the file to process
            
        Returns:
            Dict containing 'markdown' (str) and 'images' (list)
        """
        file_ext = os.path.splitext(file_path)[1].lower()
        
        full_text = ""
        
        if file_ext == '.pdf':
            full_text = self._process_pdf(file_path)
        elif file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.webp']:
            full_text = self._process_image(file_path)
        else:
            # Fallback for other types if supported or error
            # For now, assuming images or PDF. 
            # DOCX is not directly supported by Vision API image annotation without conversion.
            # But our requirements said "PDF (Scanned/Native) - DOCX".
            # If DOCX is uploaded, we might need to convert it or just fail for GCV for now if not in scope of "OCR".
            # However, usually OCR is for images/PDFs. 
            # If the user uploads a DOCX, LandingAI might handle it (agentic-doc supports it via python-docx probably).
            # Google Vision is strictly for images.
            # For this MVP, I will raise error for non-image/pdf for Google Vision.
            raise ValueError(f"Unsupported file type for Google Vision: {file_ext}")

        return {
            "markdown": full_text,
            "images": []
        }

    def _process_image(self, file_path: str) -> str:
        """Process a single image file."""
        try:
            with io.open(file_path, 'rb') as image_file:
                content = image_file.read()

            image = vision.Image(content=content)
            response = self.client.text_detection(image=image)
            
            if response.error.message:
                logger.error(f"Google Vision API error: {response.error.message}")
                raise RuntimeError("OCR processing failed")

            texts = response.text_annotations
            if texts:
                return texts[0].description
            return ""
        except Exception as e:
            logger.error(f"Image processing failed: {e}", exc_info=True)
            raise RuntimeError("Failed to process image")

    def _process_pdf(self, file_path: str) -> str:
        """Process PDF by converting pages to images."""
        try:
            doc = fitz.open(file_path)
            full_text = []
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                pix = page.get_pixmap()
                img_bytes = pix.tobytes("png")
                
                image = vision.Image(content=img_bytes)
                response = self.client.text_detection(image=image)
                
                if response.error.message:
                    logger.error(f"Google Vision API error on page {page_num + 1}: {response.error.message}")
                    raise RuntimeError(f"OCR failed on page {page_num + 1}")
                    
                texts = response.text_annotations
                if texts:
                    full_text.append(f"## Page {page_num + 1}\n\n{texts[0].description}\n")
                    
            return "\n".join(full_text)
        except Exception as e:
            logger.error(f"PDF processing failed: {e}", exc_info=True)
            raise RuntimeError("Failed to process PDF")
