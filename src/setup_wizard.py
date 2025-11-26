"""
Setup Wizard for First-Time Configuration.

This module provides a user-friendly setup wizard that guides users
through configuring their API keys when they first run the application.
"""

import streamlit as st
import json
import logging
from typing import Optional
from utils.api_config import get_api_key_manager

logger = logging.getLogger(__name__)


def validate_google_credentials(creds_content: str) -> bool:
    """
    Validate Google credentials JSON format.
    
    Args:
        creds_content: JSON string content
        
    Returns:
        True if valid, False otherwise
    """
    try:
        creds = json.loads(creds_content)
        # Check for required fields
        required_fields = ['type', 'project_id', 'private_key_id', 'private_key', 'client_email']
        return all(field in creds for field in required_fields)
    except json.JSONDecodeError:
        return False
    except Exception as e:
        logger.error(f"Validation error: {e}")
        return False


def show_setup_wizard():
    """Display the setup wizard UI."""
    
    st.markdown("""
    <style>
        /* Setup Wizard Specific Styles */
        .setup-container {
            max-width: 800px;
            margin: 0 auto;
            padding: 40px 20px;
        }
        .setup-header {
            text-align: center;
            margin-bottom: 40px;
        }
        .setup-icon {
            font-size: 80px;
            margin-bottom: 20px;
        }
        .setup-title {
            font-size: 2.5em;
            font-weight: 700;
            margin-bottom: 10px;
            background: linear-gradient(90deg, #005AC8 0%, #8E44AD 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        .setup-subtitle {
            font-size: 1.2em;
            color: #A3A8B8;
            margin-bottom: 40px;
        }
        .step-card {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 16px;
            padding: 24px;
            margin-bottom: 24px;
        }
        .step-number {
            display: inline-block;
            background: linear-gradient(90deg, #005AC8 0%, #8E44AD 100%);
            color: white;
            width: 32px;
            height: 32px;
            border-radius: 50%;
            text-align: center;
            line-height: 32px;
            font-weight: bold;
            margin-right: 12px;
        }
        .step-title {
            font-size: 1.3em;
            font-weight: 600;
            margin-bottom: 12px;
        }
        .help-text {
            background: rgba(0, 90, 200, 0.1);
            border-left: 4px solid #005AC8;
            padding: 12px 16px;
            border-radius: 8px;
            margin: 12px 0;
            font-size: 0.9em;
        }
        .warning-text {
            background: rgba(220, 38, 38, 0.1);
            border-left: 4px solid #dc2626;
            padding: 12px 16px;
            border-radius: 8px;
            margin: 12px 0;
            font-size: 0.9em;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown("""
    <div class="setup-container">
        <div class="setup-header">
            <div class="setup-icon">🚀</div>
            <div class="setup-title">Welcome to Ocertly!</div>
            <div class="setup-subtitle">Let's set up your API keys to get started</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Instructions
    st.info("""
    **Why do you need API keys?**
    
    Ocertly uses AI-powered OCR services to convert your documents to Markdown. 
    To use these services, you need to provide your own API keys:
    
    - **LandingAI**: For complex documents with tables, forms, and graphs
    - **Google Cloud Vision**: For simple text extraction
    
    Your keys are stored **encrypted** on your computer and never shared.
    """)
    
    st.markdown("---")
    
    # Initialize session state for wizard
    if 'wizard_step' not in st.session_state:
        st.session_state.wizard_step = 1
    
    # Step 1: LandingAI API Key
    st.markdown("""
    <div class="step-card">
        <div class="step-title">
            <span class="step-number">1</span>
            LandingAI API Key
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="help-text">
        📝 <strong>How to get your LandingAI API key:</strong><br>
        1. Go to <a href="https://landing.ai/" target="_blank">landing.ai</a><br>
        2. Sign up or log in to your account<br>
        3. Navigate to API Keys section<br>
        4. Generate a new API key
    </div>
    """, unsafe_allow_html=True)
    
    landingai_key = st.text_input(
        "LandingAI API Key",
        type="password",
        placeholder="Enter your LandingAI API key",
        help="Your key will be encrypted before storage"
    )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Step 2: Google Cloud Vision Credentials
    st.markdown("""
    <div class="step-card">
        <div class="step-title">
            <span class="step-number">2</span>
            Google Cloud Vision Credentials
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="help-text">
        📝 <strong>How to get your Google Cloud credentials:</strong><br>
        1. Go to <a href="https://console.cloud.google.com/" target="_blank">Google Cloud Console</a><br>
        2. Create a new project or select existing one<br>
        3. Enable the Cloud Vision API<br>
        4. Go to "IAM & Admin" → "Service Accounts"<br>
        5. Create a service account and download JSON key file
    </div>
    """, unsafe_allow_html=True)
    
    google_creds_file = st.file_uploader(
        "Upload Google Credentials JSON",
        type=['json'],
        help="Upload the JSON file you downloaded from Google Cloud Console"
    )
    
    # Display file info if uploaded
    if google_creds_file:
        creds_content = google_creds_file.read().decode('utf-8')
        if validate_google_credentials(creds_content):
            st.success("✅ Valid Google credentials JSON detected")
            # Store in session state for later use
            st.session_state.google_creds_content = creds_content
        else:
            st.error("❌ Invalid Google credentials format. Please upload a valid JSON file.")
            st.session_state.google_creds_content = None
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Optional: Skip setup warning
    st.markdown("""
    <div class="warning-text">
        ⚠️ <strong>Note:</strong> You need at least one API key to use the application.
        You can configure the other key later in Settings.
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Action buttons
    col1, col2 = st.columns([1, 1])
    
    with col1:
        if st.button("⏭️ Skip Setup", use_container_width=True):
            st.warning("You can configure API keys later in the Settings page.")
            st.session_state.setup_skipped = True
    
    with col2:
        # Determine if we can proceed
        has_landingai = bool(landingai_key and len(landingai_key.strip()) > 0)
        has_google = bool(google_creds_file and st.session_state.get('google_creds_content'))
        can_save = has_landingai or has_google
        
        if st.button("💾 Save & Continue", use_container_width=True, disabled=not can_save, type="primary"):
            api_manager = get_api_key_manager()
            
            with st.spinner("Saving your API keys securely..."):
                success = api_manager.save_api_keys(
                    landingai_key=landingai_key if has_landingai else None,
                    google_creds_content=st.session_state.get('google_creds_content')
                )
            
            if success:
                st.success("✅ API keys saved successfully!")
                st.balloons()
                st.session_state.setup_complete = True
                
                # Show what was configured
                configured = []
                if has_landingai:
                    configured.append("LandingAI")
                if has_google:
                    configured.append("Google Cloud Vision")
                
                st.info(f"✓ Configured: {', '.join(configured)}")
                st.info("Redirecting to main app...")
                
                # Trigger rerun after short delay
                import time
                time.sleep(2)
                st.rerun()
            else:
                st.error("❌ Failed to save API keys. Please try again.")


def show_compact_setup_wizard():
    """Display a compact version of the setup wizard in sidebar."""
    
    st.sidebar.warning("⚠️ API Keys Not Configured")
    st.sidebar.markdown("---")
    
    with st.sidebar.expander("🔑 Quick Setup", expanded=True):
        st.markdown("**LandingAI API Key**")
        landingai_key = st.text_input(
            "LandingAI Key",
            type="password",
            key="sidebar_landingai",
            label_visibility="collapsed"
        )
        
        st.markdown("**Google Credentials**")
        google_creds_file = st.file_uploader(
            "Google JSON",
            type=['json'],
            key="sidebar_google",
            label_visibility="collapsed"
        )
        
        google_creds_content = None
        if google_creds_file:
            google_creds_content = google_creds_file.read().decode('utf-8')
            if not validate_google_credentials(google_creds_content):
                st.error("Invalid JSON")
                google_creds_content = None
        
        if st.button("💾 Save Keys", use_container_width=True):
            has_landingai = bool(landingai_key and len(landingai_key.strip()) > 0)
            has_google = bool(google_creds_content)
            
            if not (has_landingai or has_google):
                st.error("Add at least one key")
            else:
                api_manager = get_api_key_manager()
                success = api_manager.save_api_keys(
                    landingai_key=landingai_key if has_landingai else None,
                    google_creds_content=google_creds_content
                )
                
                if success:
                    st.success("✅ Saved!")
                    st.rerun()
                else:
                    st.error("❌ Failed")

