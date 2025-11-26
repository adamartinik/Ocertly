from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseProcessor(ABC):
    """Abstract base class for document processors."""
    
    @abstractmethod
    def process(self, file_path: str) -> Dict[str, Any]:
        """
        Process a document file and return the result.
        
        Args:
            file_path: Path to the file to process
            
        Returns:
            Dict containing 'markdown' (str) and 'images' (list)
        """
        pass
