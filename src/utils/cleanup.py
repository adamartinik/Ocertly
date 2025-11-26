"""
Utility functions for cleaning up temporary files.
"""
import time
import os
import logging
from pathlib import Path
from config import Config

logger = logging.getLogger(__name__)

def cleanup_old_files(max_age_hours: int = None):
    """
    Delete files older than max_age_hours from temp directory.
    
    Args:
        max_age_hours: Maximum age in hours (defaults to Config.TEMP_FILE_MAX_AGE_HOURS)
    """
    if max_age_hours is None:
        max_age_hours = Config.TEMP_FILE_MAX_AGE_HOURS
    
    if not Config.TEMP_DIR.exists():
        return
    
    now = time.time()
    deleted_count = 0
    failed_count = 0
    
    for file_path in Config.TEMP_DIR.glob("*"):
        if file_path.is_file():
            try:
                file_age_hours = (now - os.path.getmtime(file_path)) / 3600
                
                if file_age_hours > max_age_hours:
                    file_path.unlink()
                    deleted_count += 1
                    logger.info(f"Deleted old file: {file_path.name} (age: {file_age_hours:.1f}h)")
                    
            except Exception as e:
                failed_count += 1
                logger.error(f"Failed to delete {file_path.name}: {e}")
    
    if deleted_count > 0:
        logger.info(f"Cleanup complete: {deleted_count} files deleted, {failed_count} failed")

def get_temp_dir_size() -> float:
    """
    Calculate total size of temp directory in MB.
    
    Returns:
        Size in megabytes
    """
    if not Config.TEMP_DIR.exists():
        return 0.0
    
    total_size = 0
    for file_path in Config.TEMP_DIR.glob("*"):
        if file_path.is_file():
            total_size += file_path.stat().st_size
    
    return total_size / (1024 * 1024)  # Convert to MB

