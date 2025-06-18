import streamlit as st
from core.session_manager import initialize_session_state

# Page config
st.set_page_config(
    page_title="ILLUMULS 2025 - Storytelling Studio",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Client loaders
from core.ai_clients import get_llm, get_image_client, get_tts
from components.sidebar import sidebar
from components.header import header
from components.welcome_tab import render_welcome
from components.builder_tab import render_builder
from components.scene_tab import render_scene
from components.narrator_tab import render_narrator
from components.feedback_tab import render_feedback
from components.settings_tab import render_settings

# Tabs
TABS = ["Welcome", "Builder", "Scene", "Narrator", "Feedback", "Settings"]


def main():
    initialize_session_state()  # 👈 Required to set default session keys
    sidebar()
    header()

    llm_client = get_llm()
    image_client = get_image_client()
    tts_client = get_tts()

    selected_tab = st.selectbox("Navigate to", TABS)

    if selected_tab == "Welcome":
        render_welcome()
    elif selected_tab == "Builder":
        render_builder(llm_client, tts_client)
    elif selected_tab == "Scene":
        render_scene(llm_client, image_client, tts_client)
    elif selected_tab == "Narrator":
        render_narrator(tts_client)
    elif selected_tab == "Feedback":
        render_feedback()
    elif selected_tab == "Settings":
        render_settings()


if __name__ == "__main__":
    main()
