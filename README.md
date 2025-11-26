# 📄 Ocertly

**Transform your documents into Markdown with AI-powered OCR**

Ocertly is a beautiful, user-friendly Streamlit application that converts scanned PDFs, images, and documents into clean, editable Markdown format using state-of-the-art OCR APIs.

![Version](https://img.shields.io/badge/version-2.1-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

---

## ✨ Features

### 🎯 Core Functionality
- **Multiple OCR Engines**: Choose between LandingAI (complex documents) or Google Cloud Vision (simple text)
- **Wide Format Support**: PDF, DOCX, PNG, JPG, JPEG, BMP, WEBP
- **Smart Processing**: Automatically handles multi-page PDFs
- **Live Preview**: See your converted Markdown instantly
- **One-Click Download**: Export to `.md` files with original filenames

### 🔐 Secure API Key Management (New in v2.1!)
- **Encrypted Storage**: All API keys encrypted using `cryptography.fernet`
- **Setup Wizard**: Beautiful first-time setup experience
- **Settings Page**: Easy API key management
- **Privacy First**: Keys stored locally in `~/.ocertly/` (never shared)
- **Live Status**: Real-time indicators showing configured services

### 🎨 Beautiful UI
- **Modern Design**: Gradient backgrounds, smooth animations
- **Dark/Light Mode**: Theme switcher in sidebar
- **Responsive Layout**: Works on any screen size
- **Progress Indicators**: Visual feedback during processing

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd Ocertly

# Install dependencies
pip install -r requirements.txt
```

### 2. Run the Application

```bash
streamlit run src/main.py
```

The app will open in your browser at `http://localhost:8501`

### 3. First-Time Setup

On first launch, you'll see the **Setup Wizard**:

1. **Enter your LandingAI API key** (optional)
   - Get it from [landing.ai](https://landing.ai/)
   
2. **Upload Google Cloud credentials** (optional)
   - Download JSON from [Google Cloud Console](https://console.cloud.google.com/)
   
3. **Save & Continue** ✅

> **Note**: You need at least **one** API key to use the app. You can configure the other later in Settings.

---

## 🔑 API Key Setup

### LandingAI (Complex Documents)

**Best for**: Tables, forms, graphs, complex layouts

1. Go to [landing.ai](https://landing.ai/)
2. Sign up / Log in
3. Navigate to **API Keys** section
4. Generate a new API key
5. Paste it into Ocertly Setup Wizard

**Pricing**: ~$0.003/page

---

### Google Cloud Vision (Simple Text)

**Best for**: Plain text, simple documents, fast processing

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing)
3. Enable **Cloud Vision API**
4. Go to **IAM & Admin** → **Service Accounts**
5. Create service account → Download JSON key
6. Upload the JSON file in Ocertly Setup Wizard

**Pricing**: ~$0.0015/page

---

## 📖 Usage

### Basic Workflow

1. **Upload Document**
   - Drag & drop or click to browse
   - Max size: 100MB
   
2. **Choose OCR Method**
   - 🧠 **Complex Document (LandingAI)**: Tables, forms, graphs
   - 🔍 **Simple Text (Google Vision)**: Fast text extraction
   
3. **Process**
   - Click "Start Processing 🚀"
   - Watch the progress bar
   
4. **Download**
   - Preview rendered Markdown or raw code
   - Click "📥 Download Markdown"

### Managing API Keys

**Access Settings:**
- Click **⚙️ Settings** button in sidebar

**Update Keys:**
- Expand "Update LandingAI API Key" or "Update Google Cloud Vision Credentials"
- Enter new key / Upload new JSON
- Click **💾 Update**

**Clear All Keys:**
- Scroll to **Danger Zone**
- Click **🗑️ Clear All Keys**
- Confirm deletion

---

## 🗂️ Project Structure

```
Ocertly/
├── src/
│   ├── main.py                    # Main Streamlit app
│   ├── config.py                  # Configuration management
│   ├── setup_wizard.py            # First-time setup UI
│   ├── settings_page.py           # API key settings UI
│   │
│   ├── processors/
│   │   ├── base_processor.py      # Base processor interface
│   │   ├── landingai_processor.py # LandingAI integration
│   │   └── google_vision_processor.py # Google Vision integration
│   │
│   ├── utils/
│   │   ├── api_config.py          # Encrypted API key manager
│   │   ├── file_handler.py        # File upload/save handling
│   │   └── cleanup.py             # Temp file cleanup
│   │
│   └── rag/
│       └── gemini_client.py       # Future: Gemini integration
│
├── temp/                          # Temporary uploads (gitignored)
├── output/                        # Generated files (gitignored)
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

---

## 🔐 Security & Privacy

### Encryption Details

- **Algorithm**: Fernet (symmetric encryption)
- **Key Storage**: `~/.ocertly/.key` (chmod 600 on Unix)
- **Config Storage**: `~/.ocertly/config.json` (encrypted)
- **Google Creds**: `~/.ocertly/google_credentials.json` (raw JSON, chmod 600)

### Best Practices

✅ **DO:**
- Keep your `~/.ocertly/` directory secure
- Use separate API keys for different projects
- Monitor API usage on provider dashboards

❌ **DON'T:**
- Share your `~/.ocertly/` directory
- Commit API keys to version control
- Use production keys in development

---

## 🛠️ Configuration

### Environment Variables (Legacy)

For backwards compatibility, you can still use `.env` file:

```env
LANDINGAI_API_KEY=your_key_here
GOOGLE_APPLICATION_CREDENTIALS=./google_credentials.json
```

> **Note**: Encrypted storage (new method) takes priority over `.env` file.

### File Limits

- **Max file size**: 100MB (configurable in `config.py`)
- **Temp file retention**: 24 hours (auto-cleanup)

---

## 🐛 Troubleshooting

### "No API keys configured"
- Run the app and complete Setup Wizard
- Or go to **⚙️ Settings** → Update keys

### "Invalid Google credentials format"
- Make sure you uploaded the JSON file (not a screenshot)
- File should contain: `type`, `project_id`, `private_key`, etc.

### "Module not found: cryptography"
```bash
pip install -r requirements.txt
```

### Dark/Light mode looks broken
- Try toggling the theme switch in sidebar
- Clear browser cache and refresh

---

## 📦 Dependencies

- `streamlit>=1.29.0` - Web UI framework
- `agentic-doc>=0.1.0` - LandingAI OCR
- `google-cloud-vision>=3.4.0` - Google Cloud Vision
- `cryptography>=41.0.0` - API key encryption
- `python-dotenv>=1.0.0` - Environment variables
- `python-docx>=1.1.0` - DOCX support
- `PyMuPDF>=1.23.8` - PDF processing

---

## 🗺️ Roadmap

### Phase 1: OCR Tool ✅ (Current)
- [x] File upload & processing
- [x] LandingAI integration
- [x] Google Vision integration
- [x] Markdown preview & download
- [x] Encrypted API key management
- [x] Setup wizard & settings page

### Phase 2: RAG Integration (Planned)
- [ ] Gemini File Search integration
- [ ] Automatic upload to Google Drive
- [ ] RAG-powered document Q&A
- [ ] Batch processing

### Phase 3: Advanced Features (Future)
- [ ] Custom OCR model training
- [ ] Multi-language support
- [ ] Table extraction & CSV export
- [ ] Cloud deployment

---

## 👨‍💻 Author

**Adam Martinik**

---

## 📄 License

MIT License - feel free to use this project for personal or commercial purposes.

---

## 🙏 Acknowledgments

- [LandingAI](https://landing.ai/) - Advanced OCR capabilities
- [Google Cloud Vision](https://cloud.google.com/vision) - Fast text extraction
- [Streamlit](https://streamlit.io/) - Beautiful Python web apps
- [Cryptography](https://cryptography.io/) - Secure key storage

---

## 💡 Tips & Tricks

### Best Results

1. **Use LandingAI for**:
   - Scanned documents with tables
   - Forms with checkboxes
   - Invoices, receipts
   - Technical diagrams

2. **Use Google Vision for**:
   - Simple text documents
   - Quick previews
   - Cost-effective processing
   - High-volume batches

### Cost Optimization

- Start with Google Vision (cheaper)
- Use LandingAI only for complex docs
- Monitor usage in API dashboards
- Set up billing alerts

---

**Made with ❤️ and AI**

*Version 2.1 - Now with encrypted API key management!*

