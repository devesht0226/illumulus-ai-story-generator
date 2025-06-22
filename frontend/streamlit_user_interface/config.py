# config.py
import streamlit as st
from typing import Any

DEFAULT_APP_CONFIG: dict[str, Any] = {
    "llm_endpoint": "https://llm.srv.webis.de/api/chat", # No changes needed in this file
    "llm_model": "default",
    "llm_temperature": 0.7,
    "llm_max_tokens": 50,
    "tts_model_name": "tts_models/multilingual/multi-dataset/xtts_v2",
    # New settings for image style
    "available_image_styles": ["(None)", "Photorealistic", "Digital Art", "Fantasy Concept Art", "Pencil Sketch", "Watercolor", "Anime", "Lego Bricks"],
    "default_image_style": "(None)",
    # Image client URLs are hardcoded in its class, shown for info in settings tab
}

def init_settings():
    """Initializes settings in session state if not already present."""
    if "app_config" not in st.session_state:
        st.session_state.app_config = DEFAULT_APP_CONFIG.copy()

def get_setting(key: str, default_value=None):
    """Gets a specific setting, falling back to default if necessary."""
    init_settings() # Ensure settings are initialized
    return st.session_state.app_config.get(key, DEFAULT_APP_CONFIG.get(key, default_value))

def update_setting(key: str, value):
    """Updates a specific setting in session state."""
    init_settings() # Ensure settings are initialized
    st.session_state.app_config[key] = value

def get_all_settings():
    """Returns a copy of all current settings."""
    init_settings()
    return st.session_state.app_config.copy()