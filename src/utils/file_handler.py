import re
from pathlib import Path
from datetime import datetime
from streamlit.runtime.uploaded_file_manager import UploadedFile
from config import Config

def save_uploaded_file(uploaded_file: UploadedFile) -> Path:
    """
    Securely save a Streamlit UploadedFile to the temporary directory.
    
    Args:
        uploaded_file: The file object from st.file_uploader
        
    Returns:
        Path to the saved file
        
    Raises:
        ValueError: If filename is invalid or path traversal detected
    """
    # Ensure temp directory exists
    Config.ensure_directories()
    
    # SECURITY: Sanitize filename to prevent path traversal attacks
    # Remove any directory separators and dangerous characters
    original_name = uploaded_file.name
    
    # Remove path separators and keep only safe characters
    safe_name = re.sub(r'[^\w\s.-]', '', original_name)
    safe_name = safe_name.replace('..', '').replace('/', '').replace('\\', '')
    
    # Ensure filename is not empty after sanitization
    if not safe_name or safe_name.strip() == '':
        safe_name = "uploaded_file"
    
    # Add timestamp to prevent collisions and identify when file was uploaded
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    safe_name = f"{timestamp}_{safe_name}"
    
    file_path = Config.TEMP_DIR / safe_name
    
    # SECURITY: Double-check path is within TEMP_DIR (prevent path traversal)
    try:
        file_path_resolved = file_path.resolve()
        temp_dir_resolved = Config.TEMP_DIR.resolve()
        
        if not str(file_path_resolved).startswith(str(temp_dir_resolved)):
            raise ValueError("Path traversal attempt detected")
    except Exception as e:
        raise ValueError(f"Invalid file path: {e}")
    
    # Save file
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
        
    return file_path
