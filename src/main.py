import streamlit as st
import time
import logging
from pathlib import Path
from config import Config
from processors.landingai_processor import LandingAIProcessor
from processors.google_vision_processor import GoogleVisionProcessor
from utils.file_handler import save_uploaded_file
from utils.cleanup import cleanup_old_files
from setup_wizard import show_setup_wizard
from settings_page import show_settings_page, show_settings_button_in_sidebar

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# 1. Global Settings
st.set_page_config(
    page_title="Ocertly",
    page_icon="🅫",
    layout="wide",
    initial_sidebar_state="expanded"
)

def init_session_state():
    """Initialize session state variables."""
    if 'processed_markdown' not in st.session_state:
        st.session_state.processed_markdown = None
    if 'processing_complete' not in st.session_state:
        st.session_state.processing_complete = False
    if 'selected_processor' not in st.session_state:
        st.session_state.selected_processor = "LandingAI" # Default
    if 'dark_mode' not in st.session_state:
        st.session_state.dark_mode = True

def inject_css(dark_mode: bool):
    """Inject CSS with dynamic variables based on theme."""
    
    # Theme Variables
    if dark_mode:
        bg_color = "linear-gradient(135deg, #0E1117 0%, #1f1535 100%)"
        text_color = "#FFFFFF"
        text_color_secondary = "#A3A8B8"
        card_bg = "#1E1E1E"
        sidebar_bg = "rgba(255, 255, 255, 0.05)"
        border_color = "rgba(255, 255, 255, 0.1)"
        file_card_bg = "#262730"
        toggle_bg = "#dc2626"
        toggle_bg_hover = "#ef4444"
        button_bg = "#2d2d2d"
        button_text = "#FFFFFF"
        button_bg_hover = "#3d3d3d"
    else:
        bg_color = "linear-gradient(135deg, #F0F4F8 0%, #D8D0E8 100%)"
        text_color = "#000000"
        text_color_secondary = "#333333"
        card_bg = "#FFFFFF"
        sidebar_bg = "rgba(0, 0, 0, 0.05)"
        border_color = "rgba(0, 0, 0, 0.1)"
        file_card_bg = "#FFFFFF"
        toggle_bg = "#1e3a8a"
        toggle_bg_hover = "#1e40af"
        button_bg = "#E8E8E8"
        button_text = "#1a1a1a"
        button_bg_hover = "#D0D0D0"

    st.markdown(f"""
    <style>
        /* Global Font & Colors */
        :root {{
            --complex-purple: #8E44AD;
            --simple-teal: #16A085;
            --primary-blue: #005AC8;
            --bg-color: {bg_color};
            --text-color: {text_color};
            --text-color-secondary: {text_color_secondary};
            --card-bg: {card_bg};
            --file-card-bg: {file_card_bg};
            --toggle-bg: {toggle_bg};
            --toggle-bg-hover: {toggle_bg_hover};
            --button-bg: {button_bg};
            --button-text: {button_text};
            --button-bg-hover: {button_bg_hover};
        }}
        
        html, body, [class*="css"] {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            color: var(--text-color);
            background-color: var(--bg-color);
        }}
        
        /* Force Streamlit Main Container Background & Text */
        .stApp {{
            background: var(--bg-color) !important;
            color: var(--text-color) !important;
        }}

        /* Hide Streamlit Default Elements */
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        
        /* Make Header Transparent but Visible (so sidebar toggle works) */
        [data-testid="stHeader"] {{
            background-color: transparent !important;
        }}
        
        /* Hide the decoration line */
        [data-testid="stDecoration"] {{
            visibility: hidden;
        }}

        /* Rounded Corners (Squircles) */
        .stButton > button, .stTextInput > div > div > input, .stSelectbox > div > div {{
            border-radius: 12px !important;
        }}
        
        /* Button Styling - Theme-aware */
        .stButton > button {{
            background-color: var(--button-bg) !important;
            color: var(--button-text) !important;
            border: 1px solid rgba(0, 0, 0, 0.1) !important;
        }}
        .stButton > button:hover {{
            background-color: var(--button-bg-hover) !important;
        }}
        
        /* Download Button - Theme-aware */
        .stDownloadButton > button {{
            background-color: var(--button-bg) !important;
            color: var(--button-text) !important;
            border: 1px solid rgba(0, 0, 0, 0.1) !important;
        }}
        .stDownloadButton > button:hover {{
            background-color: var(--button-bg-hover) !important;
        }}
        
        /* Code Block - Theme-aware background */
        .stCodeBlock {{
            background-color: var(--card-bg) !important;
        }}
        .stCodeBlock code {{
            background-color: var(--card-bg) !important;
        }}
        
        /* Invisible card selection buttons - make them transparent overlays */
        button[data-testid="baseButton-secondary"] {{
            background: transparent !important;
            border: none !important;
            color: transparent !important;
            font-size: 0 !important;
            padding: 0 !important;
            min-height: 220px !important;
            height: 220px !important;
            margin-top: -220px !important;
            position: relative !important;
            z-index: 100 !important;
            cursor: pointer !important;
        }}
        button[data-testid="baseButton-secondary"]:hover {{
            background: transparent !important;
        }}
        button[data-testid="baseButton-secondary"] > div {{
            padding: 0 !important;
            margin: 0 !important;
        }}
        button[data-testid="baseButton-secondary"] p {{
            display: none !important;
        }}

        /* Sidebar - Frosted Glass Effect */
        [data-testid="stSidebar"] {{
            background-color: {sidebar_bg};
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border-right: 1px solid {border_color};
        }}
        
        /* Sidebar Text Color */
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{
            color: var(--text-color) !important;
        }}
        [data-testid="stSidebar"] .stHeading {{
            color: var(--text-color) !important;
        }}
        [data-testid="stSidebar"] h3 {{
            color: var(--text-color) !important;
        }}

        /* Toggle Button Styling - Multiple selectors for better coverage */
        [data-testid="stSidebar"] button[kind="secondary"],
        [data-testid="stSidebar"] .stButton > button,
        [data-testid="stSidebar"] button[data-baseweb="button"] {{
            background-color: var(--toggle-bg) !important;
            color: white !important;
            border: none !important;
        }}
        [data-testid="stSidebar"] button[kind="secondary"]:hover,
        [data-testid="stSidebar"] .stButton > button:hover,
        [data-testid="stSidebar"] button[data-baseweb="button"]:hover {{
            background-color: var(--toggle-bg-hover) !important;
        }}

        /* Status Dots */
        .status-dot {{
            height: 8px;
            width: 8px;
            border-radius: 50%;
            display: inline-block;
            margin-left: 6px;
            box-shadow: 0 0 5px rgba(0,0,0,0.2);
        }}
        .status-green {{ background-color: #2ECC71; box-shadow: 0 0 8px #2ECC71; }}
        .status-red {{ background-color: #E74C3C; }}

        /* File Info Card */
        .file-card {{
            background-color: var(--file_card_bg);
            border: 1px solid {border_color};
            border-radius: 16px;
            padding: 24px;
            display: flex;
            align-items: center;
            margin-bottom: 30px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.05);
        }}
        .file-icon {{
            font-size: 48px;
            margin-right: 24px;
            background: rgba(128,128,128,0.1);
            padding: 12px;
            border-radius: 12px;
        }}
        .file-details {{
            flex-grow: 1;
        }}
        .file-name {{
            font-weight: 600;
            font-size: 1.2em;
            color: var(--text-color);
            margin-bottom: 4px;
        }}
        .file-meta {{
            color: var(--text-color-secondary);
            font-size: 0.9em;
            font-family: monospace;
        }}

        /* Method Selector Cards */
        .method-card-container {{
            border-radius: 16px;
            padding: 24px;
            height: 220px;
            transition: all 0.3s ease;
            cursor: pointer;
            position: relative;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }}
        
        /* Complex Card Styles */
        .card-complex {{
            background: linear-gradient(145deg, rgba(142, 68, 173, 0.1), var(--card-bg));
            border: 2px solid transparent;
        }}
        .card-complex:hover {{
            border-color: rgba(142, 68, 173, 0.5);
            box-shadow: 0 0 20px rgba(142, 68, 173, 0.15);
            transform: translateY(-2px);
        }}
        .card-complex.selected {{
            border-color: var(--complex-purple);
            box-shadow: 0 0 30px rgba(142, 68, 173, 0.25);
            background: linear-gradient(145deg, rgba(142, 68, 173, 0.2), var(--card-bg));
        }}
        
        /* Simple Card Styles */
        .card-simple {{
            background: linear-gradient(145deg, rgba(22, 160, 133, 0.1), var(--card-bg));
            border: 2px solid transparent;
        }}
        .card-simple:hover {{
            border-color: rgba(22, 160, 133, 0.5);
            box-shadow: 0 0 20px rgba(22, 160, 133, 0.15);
            transform: translateY(-2px);
        }}
        .card-simple.selected {{
            border-color: var(--simple-teal);
            box-shadow: 0 0 30px rgba(22, 160, 133, 0.25);
            background: linear-gradient(145deg, rgba(22, 160, 133, 0.2), var(--card-bg));
        }}
        
        /* Dimmed State */
        .card-dimmed {{
            opacity: 0.5;
            filter: grayscale(0.6);
            transform: scale(0.98);
        }}

        .card-header {{
            display: flex;
            align-items: center;
            margin-bottom: 16px;
        }}
        .card-icon {{
            font-size: 32px;
            margin-right: 16px;
        }}
        .card-title {{
            font-weight: 700;
            font-size: 1.1em;
            color: var(--text-color);
        }}
        .card-desc {{
            color: var(--text-color-secondary);
            font-size: 0.95em;
            line-height: 1.5;
            flex-grow: 1;
        }}
        .card-price {{
            margin-top: 16px;
            font-family: monospace;
            color: var(--text-color-secondary);
            font-size: 0.9em;
            background: rgba(128,128,128,0.1);
            padding: 4px 8px;
            border-radius: 6px;
            align-self: flex-start;
        }}

        /* Process Button */
        div.stButton > button.primary-action {{
            background: linear-gradient(90deg, #005AC8 0%, #8E44AD 100%) !important;
            color: white !important;
            border: none !important;
            font-weight: 600 !important;
            font-size: 1.3em !important;
            padding: 18px 0 !important;
            margin-top: 20px;
            box-shadow: 0 10px 30px rgba(0, 90, 200, 0.3);
            transition: all 0.3s ease;
        }}
        div.stButton > button.primary-action:hover {{
            box-shadow: 0 15px 40px rgba(0, 90, 200, 0.5);
            transform: translateY(-2px);
        }}
        
        /* Styled File Uploader (Drop Zone) */
        [data-testid="stFileUploader"] {{
            padding: 30px;
            border: 2px dashed {border_color};
            border-radius: 16px;
            text-align: center;
            background-color: var(--card-bg); /* Use theme card bg */
            transition: all 0.3s ease;
        }}
        [data-testid="stFileUploader"]:hover {{
            border-color: var(--primary-blue);
            background-color: rgba(0, 90, 200, 0.05);
        }}
        [data-testid="stFileUploader"] section {{
            padding: 0;
            background-color: transparent !important; /* Remove default dark bg */
        }}
        /* Fix text color inside uploader */
        [data-testid="stFileUploader"] div, [data-testid="stFileUploader"] span, [data-testid="stFileUploader"] small {{
            color: var(--text-color) !important;
        }}
        /* Style the 'Browse files' button inside uploader */
        [data-testid="stFileUploader"] button {{
            background-color: {border_color};
            color: var(--text-color);
            border: none;
        }}
        
        /* Hide default 'Drag and drop file here' text */
        /* We target the span that contains the default text */
        [data-testid="stFileUploader"] section > div > div > span {{
            display: none;
        }}
        
        /* Custom upload area text */
        .upload-text {{
            font-size: 18px;
            font-weight: 500;
            color: var(--text-color);
            margin-left: 15px;
            opacity: 0.8;
        }}

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 24px;
        }}
        .stTabs [data-baseweb="tab"] {{
            height: 50px;
            white-space: pre-wrap;
            background-color: transparent;
            border-radius: 4px;
            color: var(--text-color-secondary);
            font-size: 16px;
        }}
        .stTabs [aria-selected="true"] {{
            background-color: transparent;
            color: var(--text-color);
            font-weight: bold;
            border-bottom: 2px solid #005AC8;
        }}

    </style>
    """, unsafe_allow_html=True)

def show_sidebar():
    """Render redesigned sidebar."""
    with st.sidebar:
        st.title("📄 Ocertly")
        
        st.markdown('<div style="margin-top: 20px;"></div>', unsafe_allow_html=True)
        
        # Use theme-aware colors for sidebar text
        sidebar_text_color = "#666666" if not st.session_state.dark_mode else "#A3A8B8"
        
        # Get API key status
        api_status = Config._get_api_manager().get_status()
        
        # Show status indicators
        landingai_status = "status-green" if api_status['landingai'] else "status-red"
        google_status = "status-green" if api_status['google_vision'] else "status-red"
        
        st.markdown(f"""
        <div style="display: flex; align-items: center; margin-bottom: 12px;">
            <span style="color: {sidebar_text_color}; width: 100px;">LandingAI</span>
            <span class="status-dot {landingai_status}"></span>
        </div>
        <div style="display: flex; align-items: center; margin-bottom: 24px;">
            <span style="color: {sidebar_text_color}; width: 100px;">Google Vision</span>
            <span class="status-dot {google_status}"></span>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### About App")
        st.info(
            """
            Convert any file into editable Markdown file with OCR.
            
            **How to use:**
            1. Upload your file.
            2. Choose OCR tool.
            3. Enjoy your MD !!
            
            **Version 2.1**\n
            *Author: Adam Martinik*
            """
        )
        
        # Settings button
        show_settings_button_in_sidebar()
        
        # Spacer to push toggle button slightly down
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Dark Mode Toggle
        # We use session state to trigger a rerun when changed
        toggle_label = "DAY" if st.session_state.dark_mode else "NIGHT"
        dark_mode = st.toggle(toggle_label, value=st.session_state.dark_mode, key="theme_toggle")
        if dark_mode != st.session_state.dark_mode:
            st.session_state.dark_mode = dark_mode
            st.rerun()


def main():
    """Main application entry point."""
    init_session_state()
    Config.ensure_directories()
    
    # Inject CSS based on current state (do this early for proper styling)
    inject_css(st.session_state.dark_mode)
    
    # Check if user wants to view settings
    if st.session_state.get('show_settings', False):
        show_sidebar()
        show_settings_page()
        return
    
    # SECURITY: Check if API keys are configured
    if not Config.has_api_keys():
        # Show setup wizard if no keys configured and setup not skipped
        if not st.session_state.get('setup_skipped', False):
            show_setup_wizard()
            return
    
    # Validate API keys (at least one should work)
    api_errors = Config.validate_api_keys()
    if api_errors and not st.session_state.get('setup_skipped', False):
        # Show setup wizard with error context
        st.error("⚠️ **API Key Configuration Issue**")
        for error in api_errors:
            st.error(f"- {error}")
        st.info("Please configure your API keys to continue.")
        show_setup_wizard()
        return
    
    # SECURITY: Cleanup old temporary files (run once per session)
    if 'cleanup_done' not in st.session_state:
        cleanup_old_files()
        st.session_state.cleanup_done = True
    
    show_sidebar()

    # 1. File Upload / Info Section
    if not st.session_state.get('file_uploaded'):
        header_color = "#000000" if not st.session_state.dark_mode else "#FFFFFF"
        secondary_color = "#666666" if not st.session_state.dark_mode else "#A3A8B8"
        st.markdown(f'<p style="font-size: 24px; font-weight: bold; margin-bottom: 10px; color: {header_color};">Drag & Drop your document here</p>', unsafe_allow_html=True)
        st.markdown(f'<p style="font-size: 14px; margin-bottom: 20px; color: {secondary_color};">Maximum file size: {Config.MAX_FILE_SIZE_MB}MB • PDF, DOCX, PNG, JPG, JPEG, BMP, WEBP</p>', unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "Drag & Drop your document here",
            type=Config.SUPPORTED_FORMATS,
            label_visibility="collapsed"
        )
        if uploaded_file:
            # SECURITY: Enforce file size limit
            file_size_mb = uploaded_file.size / (1024 * 1024)
            if file_size_mb > Config.MAX_FILE_SIZE_MB:
                st.error(f"❌ File too large! Maximum size: {Config.MAX_FILE_SIZE_MB}MB (Your file: {file_size_mb:.1f}MB)")
                st.stop()
            
            st.session_state.file_uploaded = True
            st.session_state.current_file = uploaded_file
            st.rerun()
    else:
        # File is uploaded
        uploaded_file = st.session_state.current_file
        
        # Custom File Info Card
        file_icon = "📄" if "pdf" in uploaded_file.type else "📝"
        st.markdown(f"""
        <div class="file-card">
            <div class="file-icon">{file_icon}</div>
            <div class="file-details">
                <div class="file-name">{uploaded_file.name}</div>
                <div class="file-meta">{uploaded_file.size / 1024:.1f} KB • {uploaded_file.type}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("❌ Remove File"):
            st.session_state.file_uploaded = False
            st.session_state.current_file = None
            st.session_state.processed_markdown = None
            st.session_state.processing_complete = False
            st.rerun()

    if st.session_state.get('file_uploaded'):
        uploaded_file = st.session_state.current_file
        
        # 2. Method Selector (Cards)
        st.subheader("OCR Method Selector")
        col1, col2 = st.columns(2)
        
        current_selection = st.session_state.selected_processor
        
        # Card 1: LandingAI (Complex)
        with col1:
            is_selected = current_selection == "LandingAI"
            card_class = "card-complex selected" if is_selected else "card-complex card-dimmed"
            
            st.markdown(f"""
            <div class="method-card-container {card_class}">
                <div>
                    <div class="card-header">
                        <span class="card-icon">🧠</span>
                        <span class="card-title">Complex Document<br>(LandingAI)</span>
                    </div>
                    <div class="card-desc">
                        Best for tables, forms, and graphs. Preserves structure.
                    </div>
                </div>
                <div class="card-price">~$0.003/page</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Add spacing
            st.markdown("<br>", unsafe_allow_html=True)
            
            if st.button("✓ Select LandingAI" if not is_selected else "✓ Selected", key="btn_landing", use_container_width=True, disabled=is_selected):
                st.session_state.selected_processor = "LandingAI"
                st.rerun()

        # Card 2: Google Vision (Simple)
        with col2:
            is_selected = current_selection == "Google Cloud Vision"
            card_class = "card-simple selected" if is_selected else "card-simple card-dimmed"
            
            st.markdown(f"""
            <div class="method-card-container {card_class}">
                <div>
                    <div class="card-header">
                        <span class="card-icon">🔍</span>
                        <span class="card-title">Simple Text<br>(Google Vision)</span>
                    </div>
                    <div class="card-desc">
                        Fast, plain text extraction. Cheaper alternative.
                    </div>
                </div>
                <div class="card-price">~$0.0015/page</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Add spacing
            st.markdown("<br>", unsafe_allow_html=True)
            
            if st.button("✓ Select Google Vision" if not is_selected else "✓ Selected", key="btn_google", use_container_width=True, disabled=is_selected):
                st.session_state.selected_processor = "Google Cloud Vision"
                st.rerun()

        # 3. Process Button
        process_btn = st.button("Start Processing 🚀", key="process_btn", use_container_width=True, type="primary")
        
        # Inject CSS to style this specific button
        st.markdown("""
        <style>
            div.stButton > button[kind="primary"] {
                background: linear-gradient(90deg, #005AC8 0%, #8E44AD 100%) !important;
                border: none !important;
                height: 60px !important;
                font-size: 1.2em !important;
                font-weight: bold !important;
                box-shadow: 0 4px 15px rgba(0, 90, 200, 0.3);
            }
        </style>
        """, unsafe_allow_html=True)

        # 4. Processing Logic
        if process_btn:
            progress_bar = st.progress(0, text="Starting...")
            
            try:
                # Simulation
                stages = [
                    (10, "📤 Uploading document..."),
                    (30, "🔍 Analyzing structure..."),
                    (50, f"🤖 Processing with {st.session_state.selected_processor}..."),
                    (80, "✨ Formatting markdown..."),
                    (90, "☁️ Syncing with Gemini...")
                ]
                
                for progress, text in stages:
                    time.sleep(0.4)
                    progress_bar.progress(progress, text=text)
                
                # Real Processing
                if st.session_state.selected_processor == "LandingAI":
                    processor = LandingAIProcessor()
                else:
                    processor = GoogleVisionProcessor()
                
                file_path = save_uploaded_file(uploaded_file)
                result = processor.process(str(file_path))
                st.session_state.processed_markdown = result['markdown']
                st.session_state.processing_complete = True
                
                progress_bar.progress(100, text="✅ Done!")
                time.sleep(0.5)
                progress_bar.empty()
                
            except Exception as e:
                st.error(f"Error: {e}")

    # 5. Results Section
    if st.session_state.processing_complete and st.session_state.processed_markdown:
        st.divider()
        
        col_actions, col_preview = st.columns([1, 2])
        
        with col_actions:
            st.subheader("Actions")
            
            # Dynamic Filename
            original_name = Path(st.session_state.current_file.name).stem
            download_name = f"{original_name}.md"
            
            st.download_button(
                label="📥 Download Markdown",
                data=st.session_state.processed_markdown,
                file_name=download_name,
                mime="text/markdown",
                use_container_width=True
            )
            
            if st.button("🔄 Start Over", use_container_width=True):
                st.session_state.processing_complete = False
                st.session_state.file_uploaded = False
                st.session_state.current_file = None
                st.rerun()



        with col_preview:
            st.subheader("Preview")
            tab1, tab2 = st.tabs(["📄 Rendered", "📝 Raw Markdown"])
            
            with tab1:
                # SECURITY: Use safe markdown rendering without unsafe_allow_html
                # This prevents XSS attacks from malicious content in OCR results
                st.markdown(st.session_state.processed_markdown)
            
            with tab2:
                st.code(st.session_state.processed_markdown, language="markdown")
                


if __name__ == "__main__":
    main()