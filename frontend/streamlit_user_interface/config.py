# config.py
import streamlit as st
from typing import Any

DEFAULT_SETTINGS: dict[str, Any] = {
    "llm_endpoint": "https://llm.srv.webis.de/api/chat", # No changes needed in this file
    "llm_model": "default",
    "llm_temperature": 0.7,
    "llm_max_tokens": 100,
    "tts_model_name": "tts_models/multilingual/multi-dataset/xtts_v2",
    # New settings for the builder tab
    "available_themes": ["Haunted Mansion", "Time Travel", "Magic", "Sci-Fi", "Lost World", "Cyberpunk Dystopia"],
    "default_themes": ["Time Travel", "Magic"],
    "default_prompt": "The old map promised an adventure unlike any other, leading to a place forgotten by time...",
    # Image client URLs are hardcoded in its class, shown for info in settings tab
}

def init_settings():
    """Initializes settings in session state if not already present."""
    if "settings" not in st.session_state:
        st.session_state.settings = DEFAULT_SETTINGS.copy()

def get_setting(key: str, default_value=None):
    """Gets a specific setting, falling back to default if necessary."""
    init_settings() # Ensure settings are initialized
    return st.session_state.settings.get(key, DEFAULT_SETTINGS.get(key, default_value))

def update_setting(key: str, value):
    """Updates a specific setting in session state."""
    init_settings() # Ensure settings are initialized
    st.session_state.settings[key] = value

def get_all_settings():
    """Returns a copy of all current settings."""
    init_settings()
    return st.session_state.settings.copy()