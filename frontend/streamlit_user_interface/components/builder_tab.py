import streamlit as st
from .style_utils import get_lego_separator_html
from .inspiration_gallery import render_inspiration_gallery

def render_builder(llm_client, tts_client):
    """ # No changes needed in this file
    Renders the Builder tab for defining story elements.
    """
    st.title("🧱 Builder's Workshop")
    st.markdown("Define the key elements of your story, one brick at a time.")

    if "builder_elements" not in st.session_state:
        st.session_state.builder_elements = {}

    # --- Characters ---
    with st.expander("👤 Characters", expanded=True):
        st.markdown("Describe the main characters in your story. Consider their personalities, backstories, and relationships.")
        character_description = st.text_area(
            "Character Details",
            value=st.session_state.builder_elements.get("characters", ""),
            height=150,
            placeholder="e.g., A brave knight, a mischievous dragon, and a wise old wizard...",
            help="Provide detailed descriptions of each character."
        )
        st.session_state.builder_elements["characters"] = character_description

    # --- Setting ---
    with st.expander("🏞️ Setting", expanded=False):
        st.markdown("Describe the environment where your story takes place. Consider the time period, location, and atmosphere.")
        setting_description = st.text_area(
            "Setting Details",
            value=st.session_state.builder_elements.get("setting", ""),
            height=150,
            placeholder="e.g., A medieval castle, a futuristic city, or a mystical forest...",
            help="Describe the key locations and overall environment of your story."
        )
        st.session_state.builder_elements["setting"] = setting_description

    # --- Plot ---
    with st.expander("📜 Plot", expanded=False):
        st.markdown("Outline the main events and conflicts in your story. What is the central problem, and how do the characters overcome it?")
        plot_description = st.text_area(
            "Plot Outline",
            value=st.session_state.builder_elements.get("plot", ""),
            height=200,
            placeholder="e.g., The knight must rescue the princess from the dragon's tower...",
            help="Provide a summary of the main events and conflicts in your story."
        )
        st.session_state.builder_elements["plot"] = plot_description

    # --- Style ---
    with st.expander("✍️ Style", expanded=False):
        st.markdown("Define the tone and style of your story. Is it humorous, serious, adventurous, or something else?")
        style_description = st.text_input(
            "Writing Style",
            value=st.session_state.builder_elements.get("style", ""),
            placeholder="e.g., Whimsical, epic fantasy, mystery...",
            help="Describe the desired writing style and tone for your story."
        )
        st.session_state.builder_elements["style"] = style_description

    # --- Story Generation ---
    st.markdown(get_lego_separator_html(), unsafe_allow_html=True)
    st.write("With these elements defined, you're ready to start building your story scene by scene!")
    st.info("Tip: Go to the **🎨 Scene** tab to start generating content for your story.")

    render_inspiration_gallery()