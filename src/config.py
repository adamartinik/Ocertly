import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Optional

# Load environment variables (for backwards compatibility)
load_dotenv()

class Config:
    """Project configuration settings."""
    
    # Paths
    BASE_DIR = Path(__file__).parent.parent
    TEMP_DIR = BASE_DIR / "temp"
    OUTPUT_DIR = BASE_DIR / "output"
    
    # Limits
    MAX_FILE_SIZE_MB = 100
    SUPPORTED_FORMATS = ["pdf", "docx", "png", "jpg", "jpeg", "bmp", "webp"]
    
    # Cleanup settings
    TEMP_FILE_MAX_AGE_HOURS = 24
    
    # Cached API manager instance
    _api_manager = None

    @classmethod
    def _get_api_manager(cls):
        """Get or create API manager instance."""
        if cls._api_manager is None:
            from utils.api_config import get_api_key_manager
            cls._api_manager = get_api_key_manager()
        return cls._api_manager
    
    @classmethod
    def get_landingai_api_key(cls) -> Optional[str]:
        """
        Get LandingAI API key from encrypted storage or .env fallback.
        
        Returns:
            API key or None if not found
        """
        # Try to get from encrypted storage first
        api_manager = cls._get_api_manager()
        key = api_manager.get_landingai_key()
        
        # Fallback to .env for backwards compatibility
        if not key:
            key = os.getenv("LANDINGAI_API_KEY")
        
        return key
    
    @classmethod
    def get_google_credentials_path(cls) -> Optional[str]:
        """
        Get Google credentials path from encrypted storage or .env fallback.
        
        Returns:
            Path to credentials file or None if not found
        """
        # Try to get from encrypted storage first
        api_manager = cls._get_api_manager()
        path = api_manager.get_google_creds_path()
        
        # Fallback to .env for backwards compatibility
        if not path:
            path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        
        return path
    
    @classmethod
    def has_api_keys(cls) -> bool:
        """
        Check if API keys are configured.
        
        Returns:
            True if at least one API key is configured
        """
        api_manager = cls._get_api_manager()
        return api_manager.has_api_keys()

    @classmethod
    def ensure_directories(cls):
        """Ensure temporary and output directories exist."""
        cls.TEMP_DIR.mkdir(parents=True, exist_ok=True)
        cls.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def validate_api_keys(cls) -> list:
        """
        Validate that required API keys are present and valid.
        
        Returns:
            List of error messages (empty if all valid)
        """
        errors = []
        
        # Check if any API keys are configured
        if not cls.has_api_keys():
            return ["No API keys configured"]
        
        # Check LandingAI API Key
        landingai_key = cls.get_landingai_api_key()
        if not landingai_key or landingai_key.strip() == "":
            errors.append("LandingAI API key not configured")
        
        # Check Google Application Credentials
        google_creds = cls.get_google_credentials_path()
        if not google_creds:
            errors.append("Google Cloud Vision credentials not configured")
        elif not Path(google_creds).exists():
            errors.append(f"Google credentials file not found: {google_creds}")
        
        # If both are missing, that's okay as long as one is configured
        if len(errors) == 2:
            return ["At least one API key (LandingAI or Google Vision) must be configured"]
        
        return []