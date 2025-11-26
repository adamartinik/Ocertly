import os
import tempfile
import time
import google.generativeai as genai
from config import Config

class GeminiClient:
    """Client for interacting with Google Gemini API for RAG."""
    
    def __init__(self):
        # Use GOOGLE_API_KEY if set, otherwise try GOOGLE_APPLICATION_CREDENTIALS logic
        # google-generativeai supports GOOGLE_API_KEY env var automatically.
        # If the user has GOOGLE_APPLICATION_CREDENTIALS set for Vision, 
        # they might need a separate API Key for Gemini or use Vertex AI.
        # The user explicitly mentioned "Gemini API", which usually uses an API Key.
        # We'll assume GOOGLE_API_KEY is present or set it if we have a specific one.
        
        # For now, we rely on the library's default env var check (GOOGLE_API_KEY).
        if not os.getenv("GOOGLE_API_KEY"):
             # If not set, maybe we can use the same key as LandingAI if it happens to be a Google key? 
             # Unlikely. We will warn if missing.
             pass

    def upload_text_as_file(self, text: str, display_name: str = "processed_doc"):
        """
        Uploads text content as a file to Gemini API.
        
        Args:
            text: The text content (markdown) to upload.
            display_name: Name for the file in Gemini.
            
        Returns:
            The uploaded file object.
        """
        # Create a temporary file
        with tempfile.NamedTemporaryFile(mode='w+', suffix='.md', delete=False) as tmp:
            tmp.write(text)
            tmp_path = tmp.name
            
        try:
            # Upload to Gemini
            print(f"Uploading file: {display_name}")
            uploaded_file = genai.upload_file(path=tmp_path, display_name=display_name)
            print(f"Uploaded: {uploaded_file.name}")
            
            # Wait for processing to complete
            while uploaded_file.state.name == "PROCESSING":
                time.sleep(1)
                uploaded_file = genai.get_file(uploaded_file.name)
                
            if uploaded_file.state.name == "FAILED":
                raise RuntimeError("File upload failed in Gemini.")
                
            return uploaded_file
            
        finally:
            # Cleanup local temp file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    def chat_with_file(self, file_obj, query: str, history: list = None):
        """
        Sends a query to Gemini with the file context.
        
        Args:
            file_obj: The uploaded file object from upload_text_as_file.
            query: The user's question.
            history: Chat history (optional).
            
        Returns:
            The response text.
        """
        model = genai.GenerativeModel(model_name="gemini-1.5-flash")
        
        # Prepare the prompt with the file
        # For a simple RAG-like experience, we can just generate content with the file and query.
        # Or use start_chat if we want history.
        
        if history is None:
            history = []
            
        # Note: 'history' in start_chat expects a specific format. 
        # For simplicity in this MVP, we might just do a single turn generation 
        # or maintain a simple list.
        # Let's try to use the file in the request.
        
        response = model.generate_content([file_obj, query])
        return response.text
