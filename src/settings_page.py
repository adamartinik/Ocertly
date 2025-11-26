"""
Settings Page for API Key Management.

This module provides a settings interface where users can view,
update, and manage their API keys after initial setup.
"""

import streamlit as st
import json
import logging
from typing import Dict, Optional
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
        required_fields = ['type', 'project_id', 'private_key_id', 'private_key', 'client_email']
        return all(field in creds for field in required_fields)
    except Exception as e:
        logger.error(f"Validation error: {e}")
        return False


def mask_api_key(key: str) -> str:
    """
    Mask an API key for display.
    
    Args:
        key: The API key to mask
        
    Returns:
        Masked version of the key
    """
    if not key or len(key) < 8:
        return "••••••••"
    
    # Show first 4 and last 4 characters
    return f"{key[:4]}{'•' * (len(key) - 8)}{key[-4:]}"


def show_settings_page():
    """Display the settings page UI."""
    
    st.markdown("""
    <style>
        /* Settings Page Specific Styles */
        .settings-header {
            margin-bottom: 30px;
        }
        .settings-title {
            font-size: 2em;
            font-weight: 700;
            margin-bottom: 10px;
        }
        .settings-subtitle {
            color: #A3A8B8;
            font-size: 1.1em;
        }
        .key-status-card {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
        }
        .key-status-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 12px;
        }
        .key-name {
            font-size: 1.2em;
            font-weight: 600;
        }
        .status-badge {
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 0.85em;
            font-weight: 600;
        }
        .status-active {
            background: rgba(46, 204, 113, 0.2);
            color: #2ECC71;
        }
        .status-inactive {
            background: rgba(231, 76, 60, 0.2);
            color: #E74C3C;
        }
        .key-value {
            font-family: monospace;
            background: rgba(0, 0, 0, 0.3);
            padding: 8px 12px;
            border-radius: 6px;
            font-size: 0.9em;
            color: #A3A8B8;
        }
        .danger-zone {
            background: rgba(220, 38, 38, 0.1);
            border: 2px solid rgba(220, 38, 38, 0.3);
            border-radius: 12px;
            padding: 20px;
            margin-top: 40px;
        }
        .danger-title {
            color: #dc2626;
            font-size: 1.3em;
            font-weight: 700;
            margin-bottom: 10px;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown("""
    <div class="settings-header">
        <div class="settings-title">⚙️ Settings</div>
        <div class="settings-subtitle">Manage your API keys and application settings</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Get API key manager
    api_manager = get_api_key_manager()
    status = api_manager.get_status()
    
    # Current Status Section
    st.subheader("📊 Current Configuration")
    
    # LandingAI Status
    landingai_key = api_manager.get_landingai_key()
    st.markdown(f"""
    <div class="key-status-card">
        <div class="key-status-header">
            <div class="key-name">🧠 LandingAI</div>
            <span class="status-badge {'status-active' if status['landingai'] else 'status-inactive'}">
                {'✓ Configured' if status['landingai'] else '✗ Not Configured'}
            </span>
        </div>
        {f'<div class="key-value">{mask_api_key(landingai_key)}</div>' if landingai_key else '<div style="color: #E74C3C;">No API key configured</div>'}
    </div>
    """, unsafe_allow_html=True)
    
    # Google Vision Status
    google_creds_path = api_manager.get_google_creds_path()
    st.markdown(f"""
    <div class="key-status-card">
        <div class="key-status-header">
            <div class="key-name">🔍 Google Cloud Vision</div>
            <span class="status-badge {'status-active' if status['google_vision'] else 'status-inactive'}">
                {'✓ Configured' if status['google_vision'] else '✗ Not Configured'}
            </span>
        </div>
        {f'<div class="key-value">{google_creds_path}</div>' if google_creds_path else '<div style="color: #E74C3C;">No credentials configured</div>'}
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Update Keys Section
    st.subheader("🔄 Update API Keys")
    
    with st.expander("Update LandingAI API Key", expanded=False):
        st.markdown("""
        Update your LandingAI API key. Leave empty to keep current key.
        """)
        
        new_landingai_key = st.text_input(
            "New LandingAI API Key",
            type="password",
            placeholder="Enter new API key",
            key="update_landingai"
        )
        
        if st.button("💾 Update LandingAI Key", key="btn_update_landingai"):
            if new_landingai_key and len(new_landingai_key.strip()) > 0:
                with st.spinner("Updating LandingAI key..."):
                    success = api_manager.save_api_keys(landingai_key=new_landingai_key)
                
                if success:
                    st.success("✅ LandingAI API key updated successfully!")
                    st.rerun()
                else:
                    st.error("❌ Failed to update API key. Please try again.")
            else:
                st.warning("Please enter a valid API key.")
    
    with st.expander("Update Google Cloud Vision Credentials", expanded=False):
        st.markdown("""
        Upload a new Google Cloud credentials JSON file. 
        This will replace your current credentials.
        """)
        
        new_google_creds = st.file_uploader(
            "Upload New Google Credentials JSON",
            type=['json'],
            key="update_google"
        )
        
        if new_google_creds:
            creds_content = new_google_creds.read().decode('utf-8')
            
            if validate_google_credentials(creds_content):
                st.success("✅ Valid Google credentials detected")
                
                if st.button("💾 Update Google Credentials", key="btn_update_google"):
                    with st.spinner("Updating Google credentials..."):
                        success = api_manager.save_api_keys(google_creds_content=creds_content)
                    
                    if success:
                        st.success("✅ Google credentials updated successfully!")
                        st.rerun()
                    else:
                        st.error("❌ Failed to update credentials. Please try again.")
            else:
                st.error("❌ Invalid Google credentials format. Please upload a valid JSON file.")
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Danger Zone
    st.markdown("""
    <div class="danger-zone">
        <div class="danger-title">⚠️ Danger Zone</div>
        <p style="color: #A3A8B8; margin-bottom: 20px;">
            Permanently delete all your API keys and credentials from this device.
            This action cannot be undone.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Clear all keys button
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col2:
        if st.button("🗑️ Clear All Keys", key="btn_clear_all", use_container_width=True, type="secondary"):
            st.session_state.confirm_clear = True
    
    # Confirmation dialog
    if st.session_state.get('confirm_clear', False):
        st.warning("⚠️ **Are you sure?** This will delete all your API keys permanently.")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("Cancel", key="btn_cancel_clear", use_container_width=True):
                st.session_state.confirm_clear = False
                st.rerun()
        
        with col2:
            if st.button("Yes, Delete Everything", key="btn_confirm_clear", use_container_width=True, type="primary"):
                with st.spinner("Clearing all API keys..."):
                    success = api_manager.clear_all_keys()
                
                if success:
                    st.success("✅ All API keys have been cleared successfully!")
                    st.session_state.confirm_clear = False
                    st.session_state.setup_complete = False
                    st.info("You will need to configure your API keys again.")
                    st.balloons()
                    
                    import time
                    time.sleep(2)
                    st.rerun()
                else:
                    st.error("❌ Failed to clear API keys. Please try again.")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Back to Home button
    if st.button("← Back to Home", key="btn_back_home"):
        st.session_state.show_settings = False
        st.rerun()


def show_settings_button_in_sidebar():
    """Display a settings button in the sidebar."""
    
    st.sidebar.markdown("---")
    
    if st.sidebar.button("⚙️ Settings", key="sidebar_settings", use_container_width=True):
        st.session_state.show_settings = True
        st.rerun()

