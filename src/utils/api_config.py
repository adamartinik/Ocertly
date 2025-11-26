"""
API Key Configuration Manager with Encryption.

This module handles secure storage and retrieval of API keys using encryption.
All keys are stored in the user's home directory (~/.ocertly/) and encrypted
using the cryptography library.
"""

import os
import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any
from cryptography.fernet import Fernet

logger = logging.getLogger(__name__)


class APIKeyManager:
    """Manages encrypted API keys stored in user's home directory."""
    
    def __init__(self):
        """Initialize the API Key Manager."""
        self.config_dir = Path.home() / ".ocertly"
        self.config_file = self.config_dir / "config.json"
        self.key_file = self.config_dir / ".key"
        self.google_creds_file = self.config_dir / "google_credentials.json"
        
        # Ensure config directory exists
        self._ensure_config_directory()
        
        # Load or create encryption key
        self.cipher = self._load_or_create_cipher()
    
    def _ensure_config_directory(self) -> None:
        """Create config directory if it doesn't exist."""
        try:
            self.config_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"Config directory ready: {self.config_dir}")
        except Exception as e:
            logger.error(f"Failed to create config directory: {e}")
            raise
    
    def _load_or_create_cipher(self) -> Fernet:
        """Load existing encryption key or create a new one."""
        try:
            if self.key_file.exists():
                # Load existing key
                key = self.key_file.read_bytes()
                logger.info("Loaded existing encryption key")
            else:
                # Create new key
                key = Fernet.generate_key()
                self.key_file.write_bytes(key)
                # Secure the key file (Unix only)
                if os.name != 'nt':  # Not Windows
                    os.chmod(self.key_file, 0o600)
                logger.info("Created new encryption key")
            
            return Fernet(key)
        except Exception as e:
            logger.error(f"Failed to load/create encryption key: {e}")
            raise
    
    def _encrypt(self, data: str) -> str:
        """Encrypt a string."""
        try:
            encrypted = self.cipher.encrypt(data.encode())
            return encrypted.decode()
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise
    
    def _decrypt(self, encrypted_data: str) -> str:
        """Decrypt a string."""
        try:
            decrypted = self.cipher.decrypt(encrypted_data.encode())
            return decrypted.decode()
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise
    
    def save_api_keys(self, landingai_key: Optional[str] = None, 
                      google_creds_content: Optional[str] = None) -> bool:
        """
        Save API keys to encrypted storage.
        
        Args:
            landingai_key: LandingAI API key
            google_creds_content: Google credentials JSON content
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Load existing config or create new
            config = self._load_config() or {}
            
            # Update LandingAI key if provided
            if landingai_key:
                config['landingai_api_key'] = self._encrypt(landingai_key)
                logger.info("LandingAI key saved")
            
            # Update Google credentials if provided
            if google_creds_content:
                # Save Google credentials as separate file
                self.google_creds_file.write_text(google_creds_content)
                if os.name != 'nt':  # Not Windows
                    os.chmod(self.google_creds_file, 0o600)
                config['google_creds_path'] = str(self.google_creds_file)
                logger.info("Google credentials saved")
            
            # Save encrypted config
            self.config_file.write_text(json.dumps(config, indent=2))
            if os.name != 'nt':  # Not Windows
                os.chmod(self.config_file, 0o600)
            
            logger.info("API keys saved successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save API keys: {e}")
            return False
    
    def _load_config(self) -> Optional[Dict[str, Any]]:
        """Load encrypted config file."""
        try:
            if not self.config_file.exists():
                return None
            
            config = json.loads(self.config_file.read_text())
            return config
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            return None
    
    def get_landingai_key(self) -> Optional[str]:
        """
        Get decrypted LandingAI API key.
        
        Returns:
            Decrypted API key or None if not found
        """
        try:
            config = self._load_config()
            if not config or 'landingai_api_key' not in config:
                return None
            
            return self._decrypt(config['landingai_api_key'])
        except Exception as e:
            logger.error(f"Failed to get LandingAI key: {e}")
            return None
    
    def get_google_creds_path(self) -> Optional[str]:
        """
        Get path to Google credentials file.
        
        Returns:
            Path to credentials file or None if not found
        """
        try:
            config = self._load_config()
            if not config or 'google_creds_path' not in config:
                return None
            
            creds_path = config['google_creds_path']
            if Path(creds_path).exists():
                return creds_path
            return None
        except Exception as e:
            logger.error(f"Failed to get Google credentials path: {e}")
            return None
    
    def has_api_keys(self) -> bool:
        """
        Check if API keys are configured.
        
        Returns:
            True if at least one API key is configured
        """
        landingai_key = self.get_landingai_key()
        google_creds = self.get_google_creds_path()
        
        return bool(landingai_key or google_creds)
    
    def clear_all_keys(self) -> bool:
        """
        Clear all stored API keys and credentials.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Remove config file
            if self.config_file.exists():
                self.config_file.unlink()
                logger.info("Removed config file")
            
            # Remove Google credentials
            if self.google_creds_file.exists():
                self.google_creds_file.unlink()
                logger.info("Removed Google credentials")
            
            # Remove encryption key
            if self.key_file.exists():
                self.key_file.unlink()
                logger.info("Removed encryption key")
            
            logger.info("All API keys cleared successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to clear API keys: {e}")
            return False
    
    def get_status(self) -> Dict[str, bool]:
        """
        Get status of configured API keys.
        
        Returns:
            Dictionary with status of each API key
        """
        return {
            'landingai': bool(self.get_landingai_key()),
            'google_vision': bool(self.get_google_creds_path())
        }


# Singleton instance
_api_key_manager: Optional[APIKeyManager] = None


def get_api_key_manager() -> APIKeyManager:
    """Get the singleton API Key Manager instance."""
    global _api_key_manager
    if _api_key_manager is None:
        _api_key_manager = APIKeyManager()
    return _api_key_manager

