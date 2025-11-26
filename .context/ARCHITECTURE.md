# OCR Tool - Technical Architecture v1.0

## System Design (Simplified)
```
┌──────────────────────────────────┐
│      Streamlit UI (main.py)      │
│  - File upload                   │
│  - Method selection              │
│  - Preview & download            │
└────────────┬─────────────────────┘
             │
      ┌──────┴──────┐
      │File Handler │
      └──────┬──────┘
             │
    ┌────────┴────────┐
    │  Router Logic   │
    └────────┬────────┘
             │
    ┌────────┼────────┐
    │        │        │
┌───▼──┐ ┌──▼───┐ ┌──▼────┐
│Landing│ │Google│ │ DOCX  │
│  AI   │ │Vision│ │Extract│
└───┬──┘ └──┬───┘ └──┬────┘
    │       │        │
    └───────┼────────┘
            │
    ┌───────▼────────┐
    │   Markdown     │
    │   Generator    │
    └───────┬────────┘
            │
    ┌───────▼────────┐
    │ Output Files   │
    │ - doc.md       │
    │ - images/      │
    └────────────────┘
```

## File Structure
```
pdf-ocr-tool/
├── .context/
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   ├── CONVENTIONS.md
│   └── CONTEXT_LOG.md
│
├── .cursorrules
├── .env
├── .gitignore
│
├── src/
│   ├── main.py              # Streamlit app
│   ├── config.py            # Configuration
│   │
│   ├── processors/
│   │   ├── __init__.py
│   │   ├── landingai_processor.py
│   │   ├── google_vision_processor.py
│   │   └── docx_processor.py
│   │
│   └── utils/
│       ├── __init__.py
│       ├── file_handler.py
│       └── markdown_generator.py
│
├── temp/                    # Temporary files (gitignored)
├── output/                  # Generated outputs (gitignored)
│
├── requirements.txt
└── README.md
```

## Component Details

### 1. Main App (`src/main.py`)
**Role:** UI and orchestration
```python
def main():
    st.title("📄 PDF OCR Tool")
    
    # File upload
    uploaded_file = st.file_uploader(...)
    
    # Method selection (if PDF)
    if file_type == "pdf":
        method = show_method_selector()
    
    # Process
    if st.button("Process"):
        result = process_file(uploaded_file, method)
        display_results(result)
```

### 2. Processors (separate modules)

**Interface:**
```python
class BaseProcessor:
    def process(self, file_path: str) -> dict:
        """
        Returns:
        {
            'markdown': str,
            'images': list[{'path': str, 'caption': str}]
        }
        """
```

**LandingAI Processor:**
```python
from agentic_doc.parse import parse

class LandingAIProcessor(BaseProcessor):
    def process(self, file_path: str) -> dict:
        results = parse(file_path)
        markdown = results.to_markdown()
        images = self.extract_images(results.chunks)
        return {'markdown': markdown, 'images': images}
```

### 3. Configuration (`src/config.py`)
```python
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Keys
    LANDINGAI_API_KEY = os.getenv("LANDINGAI_API_KEY")
    GOOGLE_CREDENTIALS = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    
    # Paths
    TEMP_DIR = "./temp"
    OUTPUT_DIR = "./output"
    
    # Limits
    MAX_FILE_SIZE_MB = 100
    SUPPORTED_FORMATS = [".pdf", ".docx"]
```

## Data Flow
```python
# Simplified
file = upload_file()
    ↓
validate(file)
    ↓
temp_path = save_temp(file)
    ↓
processor = get_processor(file.type, user_method)
    ↓
result = processor.process(temp_path)
    # result = {'markdown': str, 'images': list}
    ↓
save_output(result)
    ↓
display_preview(result['markdown'])
    ↓
cleanup_temp_files()
```

## Error Handling
```python
try:
    result = processor.process(file_path)
except APIKeyError:
    st.error("⚠️ API key not found. Check .env file")
except APIRateLimitError:
    st.warning("⏸️ Rate limit reached. Wait and retry")
except FileFormatError:
    st.error("❌ Unsupported file format")
except Exception as e:
    st.error(f"❌ Unexpected error: {str(e)}")
    logger.exception("Processing error")
finally:
    cleanup_temp_files()
```

## Dependencies
```txt
# requirements.txt
streamlit==1.29.0
agentic-doc>=0.1.0
python-docx==1.1.0
PyMuPDF==1.23.8
python-dotenv==1.0.0
```