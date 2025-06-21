# core/theme_manager.py
import streamlit as st
import toml
from pathlib import Path

DEFAULT_THEMES = {
    "Lego_Classic": {
        "primaryColor": "#E3000B",
        "secondaryBackgroundColor": "#FFCF00",
        "inputBackgroundColor": "#F0F2F6",
    },
    "Forest_Expedition": {
        "primaryColor": "#00923F",
        "secondaryBackgroundColor": "#A0522D",
        "inputBackgroundColor": "#F5F5DC",
    },
    "Deep_Sea": {
        "primaryColor": "#0055A4",
        "secondaryBackgroundColor": "#00AEEF",
        "inputBackgroundColor": "#E0FFFF",
    }
}

@st.cache_data
def load_available_themes() -> dict:
    """
    Loads theme definitions from .streamlit/config.toml.
    Falls back to default themes if the file or section is missing.
    """
    try:
        config_path = Path(__file__).parent.parent / ".streamlit" / "config.toml"
        if config_path.is_file():
            config = toml.load(config_path)
            if "app_themes" in config and isinstance(config["app_themes"], dict):
                return {name.replace("_", " "): values for name, values in config["app_themes"].items()}
    except Exception as e:
        st.warning(f"Could not load custom themes from config.toml: {e}. Using default themes.")
    
    return {name.replace("_", " "): values for name, values in DEFAULT_THEMES.items()}

def apply_theme(theme_name: str):
    available_themes = load_available_themes()
    if theme_name in available_themes:
        st.session_state.settings = available_themes[theme_name]
        st.session_state.selected_theme = theme_name

def get_current_theme_name() -> str:
    return st.session_state.get("selected_theme", "Lego Classic")