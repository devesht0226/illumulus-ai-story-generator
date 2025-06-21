import streamlit as st
import config
from image_client import WebisAPI

def render_settings():
    st.header("⚙️ Settings") # No changes needed in this file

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