# components/scene_tab.py

import streamlit as st
from llm_client import LLMClient
from image_client import WebisImageClient
from tts_client import CoquiTTSClient
from utils.ui_helpers import render_story_blog_style
from utils.scene_helpers import (
    generate_initial_scene,
    add_scene_text,
    undo_last_build,
    get_narrator_speakers,
    can_narrate_last_scene,
    narrate_last_scene,
    generate_illustration,
)
from .style_utils import get_lego_separator_html
from .inspiration_gallery import render_inspiration_gallery
from .builder_summary import render_builder_summary


def render_scene(llm: LLMClient, img: WebisImageClient, tts: CoquiTTSClient):
    st.header("🎨 Scene Creator")

    if "story_scenes" not in st.session_state: # Renamed for clarity
        st.session_state.story_scenes = []

    # If builder elements are not defined, guide the user to the Builder tab.
    if not any(st.session_state.builder_elements.values()):
        st.info("Your story begins in the 🧱 Builder's Workshop. Go there to define your story's core elements!")
        return

    # If builder elements ARE defined but no scenes exist, generate the first one automatically.
    if not st.session_state.story_scenes:
        generate_initial_scene(llm, st.session_state.builder_elements)
        # The function above will st.rerun() after completion, so we stop execution here.
        return

    # Main layout with a story area and a reference panel
    main_col, reference_col = st.columns([2, 1])

    with main_col:
        cols = st.columns([3, 1])
        with cols[0]:
            st.subheader("Your Story So Far")
        with cols[1]:
            if st.button("↩️ Undo Last Build", use_container_width=True, disabled=not st.session_state.story_scenes, help="Remove the last generated story block.", key="undo_button"):
                undo_last_build()

        render_story_blog_style(st.session_state.story_scenes)

        st.markdown(get_lego_separator_html(), unsafe_allow_html=True)
        st.subheader("Creator's Toolkit")

        tab_text, tab_image, tab_audio = st.tabs(["✍️ Write", "🖼️ Illustrate", "🎤 Narrate"])

        with tab_text:
            st.markdown("Continue the story by describing what happens next.")
            text_prompt = st.text_area("Next scene description:", height=100, key="text_prompt_area", placeholder="e.g., The knight cautiously enters the dark cave...")
            if st.button("🧱 Build Next Scene", key="build_next_scene_button", use_container_width=True):
                add_scene_text(llm, text_prompt)

        with tab_image:
            st.markdown("Generate an illustration. You can describe a new scene or leave it blank to illustrate the last part of the story.")
            image_prompt = st.text_area("Illustration prompt:", height=100, key="image_prompt_area", placeholder="e.g., A close-up of the knight's face, illuminated by a single torch.")
            if st.button("🖼️ Illustrate Scene", key="illustrate_scene_button", use_container_width=True):
                generate_illustration(img, image_prompt)

        with tab_audio:
            st.markdown("Generate audio narration for the last text scene.")
            
            speakers = get_narrator_speakers(tts)
            speaker = st.selectbox("Narrator Voice", speakers, index=0, key="scene_speaker_select") if speakers else None

            narration_disabled = not can_narrate_last_scene(speaker)
            narration_help_text = "Narration is available after a new text scene is added." if narration_disabled else "Click to generate audio for the last text block."

            if st.button("🎤 Narrate Scene", key="narrate_scene_button", disabled=narration_disabled, help=narration_help_text, use_container_width=True):
                narrate_last_scene(tts, speaker)
        
        render_inspiration_gallery()

    with reference_col:
        render_builder_summary()
