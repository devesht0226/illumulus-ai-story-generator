import streamlit as st
import toml
from pathlib import Path

# --- Define Streamlit-compatible default themes ---
DEFAULT_THEMES = {
    "Lego Classic": {
        "base": "light",
        "primaryColor": "#E3000B",            # Lego Red
        "backgroundColor": "#FFFFFF",         # White
        "secondaryBackgroundColor": "#FFCF00",# Lego Yellow
        "inputBackgroundColor": "#F0F2F6",    # Light Gray
        "textColor": "#1B1B1B",               # Dark Gray
        "font": "'IBM Plex Mono', 'Consolas', 'Menlo', 'monospace'"
    },
    "Technic Steel": {
        "base": "light",
        "primaryColor": "#212121",
        "backgroundColor": "#F5F5F5",
        "secondaryBackgroundColor": "#757575",
        "inputBackgroundColor": "#EEEEEE",
        "textColor": "#000000",
        "font": "'IBM Plex Mono', 'Consolas', 'Menlo', 'monospace'"
    },
    "Forest Expedition": {
        "base": "light",
        "primaryColor": "#00923F",
        "backgroundColor": "#FFFFFF",
        "secondaryBackgroundColor": "#A0522D",
        "inputBackgroundColor": "#F5F5DC",
        "textColor": "#1B1B1B",
        "font": "'IBM Plex Mono', 'Consolas', 'Menlo', 'monospace'"
    },
    "Deep Sea": {
        "base": "light",
        "primaryColor": "#0055A4",
        "backgroundColor": "#FFFFFF",
        "secondaryBackgroundColor": "#00AEEF",
        "inputBackgroundColor": "#E0FFFF",
        "textColor": "#0A0A0A",
        "font": "'IBM Plex Mono', 'Consolas', 'Menlo', 'monospace'"
    },
    "Friends Sunset": {
        "base": "light",
        "primaryColor": "#EC407A",
        "backgroundColor": "#FFFFFF",
        "secondaryBackgroundColor": "#FFD1DC",
        "inputBackgroundColor": "#FFF0F6",
        "textColor": "#6A1B9A",
        "font": "'IBM Plex Mono', 'Consolas', 'Menlo', 'monospace'"
    }
}

# --- Load available themes from .streamlit/config.toml (if defined) ---
@st.cache_data
def load_available_themes() -> dict:
    """
    Loads theme definitions from .streamlit/config.toml under [app_themes].
    Falls back to DEFAULT_THEMES if missing or invalid.
    """
    try:
        config_path = Path(__file__).parent.parent / ".streamlit" / "config.toml"
        if config_path.is_file():
            config = toml.load(config_path)
            if "app_themes" in config and isinstance(config["app_themes"], dict):
                return {name.replace("_", " "): values for name, values in config["app_themes"].items()}
    except Exception as e:
        st.warning(f"Could not load custom themes from config.toml: {e}. Using default themes.")
    
    return DEFAULT_THEMES

# --- Apply a selected theme to session_state ---
def apply_theme(theme_name: str):
    available_themes = load_available_themes()
    if theme_name in available_themes:
        st.session_state.settings = available_themes[theme_name]
        st.session_state.selected_theme = theme_name
    else:
        st.session_state.settings = DEFAULT_THEMES["Lego Classic"]
        st.session_state.selected_theme = "Lego Classic"

# --- Retrieve current theme name ---
def get_current_theme_name() -> str:
    return st.session_state.get("selected_theme", "Lego Classic")

# --- Retrieve current theme config ---
def get_current_theme() -> dict:
    return st.session_state.get("settings", DEFAULT_THEMES["Lego Classic"])
