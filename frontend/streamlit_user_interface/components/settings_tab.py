import streamlit as st
import config
from image_client import WebisAPI
from core.theme_manager import load_available_themes, apply_theme, get_current_theme_name

def render_settings():
    st.header("⚙️ Settings") # No changes needed in this file

    with st.expander("🎨 Theme & Appearance", expanded=True):
        available_themes = load_available_themes()
        theme_names = list(available_themes.keys())
        current_theme = get_current_theme_name()
        
        selected_theme = st.selectbox("Select a Color Theme", options=theme_names, index=theme_names.index(current_theme) if current_theme in theme_names else 0)
        if selected_theme != current_theme:
            apply_theme(selected_theme)
            st.rerun()

    with st.expander("LLM Configuration"):
        endpoint = st.text_input("Endpoint", value=config.get_setting("llm_endpoint"))
        model = st.text_input("Model", value=config.get_setting("llm_model"))
        temp = st.slider("Temperature", 0.0, 2.0, float(config.get_setting("llm_temperature")))
        tokens = st.number_input("Max Tokens", 50, 8000, int(config.get_setting("llm_max_tokens")))
        if st.button("Save LLM Settings"):
            config.update_setting("llm_endpoint", endpoint)
            config.update_setting("llm_model", model)
            config.update_setting("llm_temperature", temp)
            config.update_setting("llm_max_tokens", tokens)
            st.success("LLM settings updated.")

    with st.expander("TTS Configuration"):
        tts_model = st.text_input("TTS Model", value=config.get_setting("tts_model_name"))
        if st.button("Save TTS Settings"):
            config.update_setting("tts_model_name", tts_model)
            st.success("TTS settings updated.")

    st.subheader("Image Generation Settings (Informational)")
    st.markdown(f"- **Default API URL:** `{WebisAPI.url}`")
    st.markdown(f"- **Fallback URL:** `{WebisAPI.fallback}`")