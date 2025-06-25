import streamlit as st
from llm_client import LLMClient
from image_client import WebisImageClient
from tts_client import CoquiTTSClient, DummyTTSClient
import config

# No changes needed in this file
@st.cache_resource
def get_llm() -> LLMClient:
    """Initialize and cache the LLM client."""
    return LLMClient(
        endpoint=config.get_setting("llm_endpoint"),
        model=config.get_setting("llm_model"),
    )


@st.cache_resource
def get_image_client() -> WebisImageClient:
    """Initialize and cache the image generation client."""
    return WebisImageClient()


@st.cache_resource
def get_tts():
    """Initialize and cache the TTS client."""
    try:
        return CoquiTTSClient(
            model_name=config.get_setting("tts_model_name")
        )
    except ImportError:
        st.warning("TTS functionality not available. Text-to-speech features will be disabled.")
        return DummyTTSClient()
