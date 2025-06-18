import streamlit as st
import random
import config
from story_utils import generate_heroic_arc_seed
from utils.constants import (
    SAMPLE_NAMES, SAMPLE_ROLES, SAMPLE_TRAITS_SETS,
    SAMPLE_GENRES, SAMPLE_TONES, SAMPLE_AUDIENCES,
    SAMPLE_SETTINGS, SAMPLE_CONFLICTS, SAMPLE_OPENING_IDEAS
)
from utils.ui_helpers import render_story_blog_style


def render_builder(llm, tts):
    st.header("🛠 Story Builder")

    with st.expander("How it works 🛈", expanded=False):
        st.write("Define your character and setting, then generate an AI-crafted story seed following a classic heroic arc.")

    _init_builder_state()

    cols = st.columns(2)

    with cols[0]:
        _builder_form_inputs(llm)

    with cols[1]:
        st.subheader("Story Preview")
        render_story_blog_style(st.session_state.get("story_elements", []))
        _narrate_seed_button(tts)


def _init_builder_state():
    defaults = {
        "builder_char_name": "Alex",
        "builder_char_role": "Explorer",
        "builder_char_traits": "brave, curious",
        "builder_story_themes": config.get_setting("default_themes", ["Time Travel"]),
        "builder_story_genre": SAMPLE_GENRES[0],
        "builder_story_tone": SAMPLE_TONES[0],
        "builder_target_audience": SAMPLE_AUDIENCES[0],
        "builder_setting_snippet": "A world on the brink of change...",
        "builder_central_conflict": "faces an unexpected challenge.",
        "builder_opening_prompt": config.get_setting("default_prompt", "A new adventure begins..."),
    }

    for key, val in defaults.items():
        st.session_state.setdefault(key, val)

    st.session_state.setdefault("story_elements", [])


def _builder_form_inputs(llm):
    st.subheader("🎭 Character Core")
    st.text_input("Character Name", key="builder_char_name")
    st.text_input("Role", key="builder_char_role")
    st.text_area("Traits (comma-separated)", key="builder_char_traits")

    st.markdown("---")
    st.subheader("📸 Visual Inspiration (Optional)")
    st.camera_input("Take a picture for your character!", key="builder_camera_inspiration")

    st.markdown("---")
    st.subheader("📜 Story Foundation")
    st.selectbox("Genre", SAMPLE_GENRES, index=SAMPLE_GENRES.index(st.session_state.builder_story_genre), key="builder_story_genre")
    st.selectbox("Tone", SAMPLE_TONES, index=SAMPLE_TONES.index(st.session_state.builder_story_tone), key="builder_story_tone")
    st.selectbox("Target Audience", SAMPLE_AUDIENCES, index=SAMPLE_AUDIENCES.index(st.session_state.builder_target_audience), key="builder_target_audience")

    themes = config.get_setting("available_themes", ["Time Travel", "Magic", "Sci-Fi"])
    st.multiselect("Themes", options=themes, default=st.session_state.builder_story_themes, key="builder_story_themes")
    st.text_area("Primary Setting Snippet", key="builder_setting_snippet")
    st.text_area("Central Conflict or Goal Idea", key="builder_central_conflict")
    st.text_area("Your Custom Opening Scene / First Line", key="builder_opening_prompt")

    if st.button("🎲 Surprise Me!"):
        _surprise_inputs(themes)

    if st.button("Generate Seed"):
        _generate_seed(llm)


def _surprise_inputs(themes):
    st.session_state.builder_char_name = random.choice(SAMPLE_NAMES)
    st.session_state.builder_char_role = random.choice(SAMPLE_ROLES)
    st.session_state.builder_char_traits = random.choice(SAMPLE_TRAITS_SETS)
    st.session_state.builder_story_themes = random.sample(themes, random.randint(1, min(2, len(themes))))
    st.session_state.builder_story_genre = random.choice(SAMPLE_GENRES)
    st.session_state.builder_story_tone = random.choice(SAMPLE_TONES)
    st.session_state.builder_target_audience = random.choice(SAMPLE_AUDIENCES)
    st.session_state.builder_setting_snippet = random.choice(SAMPLE_SETTINGS)
    st.session_state.builder_opening_prompt = random.choice(SAMPLE_OPENING_IDEAS)
    st.session_state.builder_central_conflict = random.choice(SAMPLE_CONFLICTS)
    st.rerun()


def _generate_seed(llm):
    with st.spinner("Crafting your heroic opening... 📜✨"):
        placeholder = st.empty()
        combined_opening = f"{st.session_state.builder_opening_prompt}\nCharacter's central conflict/goal: {st.session_state.builder_char_name} {st.session_state.builder_central_conflict}"
        seed_text = ""

        for chunk in generate_heroic_arc_seed(
            llm,
            st.session_state.builder_char_name,
            st.session_state.builder_char_role,
            st.session_state.builder_char_traits,
            st.session_state.builder_story_themes,
            st.session_state.builder_story_genre,
            st.session_state.builder_story_tone,
            st.session_state.builder_target_audience,
            st.session_state.builder_setting_snippet,
            combined_opening,
            temperature=config.get_setting("llm_temperature"),
            max_tokens=config.get_setting("llm_max_tokens"),
        ):
            seed_text += chunk
            placeholder.markdown(seed_text + "...")

        st.session_state.story_elements = [{"type": "text", "content": seed_text}]
        st.session_state.story = seed_text
        placeholder.empty()
        st.success("🎉 Story seed generated!")
    st.rerun()


def _narrate_seed_button(tts):
    elements = st.session_state.get("story_elements", [])
    if not elements or elements[0]["type"] != "text":
        st.info("Your story seed will appear here once generated.")
        return

    text = elements[0]["content"]
    if elements[0].get("audio_path"):
        return

    speakers = []
    try:
        speakers = tts.list_speakers()
    except Exception as e:
        st.warning(f"Could not retrieve speakers: {e}")
        return

    speaker = None
    if speakers:
        speaker = st.selectbox("Narrator Voice for Seed", speakers, index=0, key="builder_seed_speaker_select")

    if st.button("🎤 Narrate Seed", disabled=not speaker):
        session_id = st.session_state.get("session_id", "anon")
        out_path = f"seed_narration_{session_id}.wav"
        try:
            with st.spinner(f"Narrating seed with '{speaker}'..."):
                tts.synthesize_to_file(text=text, speaker=speaker, language="en", file_path=out_path)
            st.session_state.story_elements[0]["audio_path"] = out_path
            st.rerun()
        except Exception as e:
            st.error(f"Error narrating seed: {e}")
