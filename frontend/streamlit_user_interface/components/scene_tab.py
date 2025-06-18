# components/scene_tab.py

import streamlit as st
import config
from utils.ui_helpers import render_story_blog_style, get_concatenated_story_text


def render_scene(llm, img, tts):
    st.header("🎨 Scene Creator")

    if "story_elements" not in st.session_state:
        st.session_state.story_elements = []

    if not st.session_state.story_elements:
        st.info("Generate a seed first in 'Builder'.")
        return

    st.subheader("Your Story So Far")
    render_story_blog_style(st.session_state.story_elements)

    st.markdown("---")
    st.subheader("Continue Your Narrative")

    # TTS voice selection
    speakers = []
    try:
        speakers = tts.list_speakers()
    except Exception as e:
        st.error(f"Could not retrieve speakers: {e}")

    speaker = st.selectbox("Narrator Voice for Scene", speakers, index=0, key="scene_speaker_select") if speakers else None

    continuation_prompt = st.text_area("What happens next? Or describe the scene for an illustration:", height=100)

    cols = st.columns([2, 1])
    with cols[0]:
        if st.button("✍️ Add to Story"):
            _add_to_story(llm, continuation_prompt)

        if _can_narrate_last_scene(speaker):
            if st.button("🎤 Narrate Last Scene", key="narrate_last_scene_button"):
                _narrate_last_scene(tts, speaker)

    with cols[1]:
        if st.button("🖼️ Generate Illustration for Last Scene"):
            _generate_illustration(img, continuation_prompt)


def _add_to_story(llm, prompt: str):
    if not prompt:
        st.warning("Please write what happens next.")
        return

    current_story = get_concatenated_story_text(st.session_state.story_elements)
    placeholder = st.empty()
    new_text = ""

    messages = [
        {"role": "assistant", "content": current_story},
        {"role": "user", "content": prompt}
    ]

    for chunk in llm.stream_chat(
        messages,
        temperature=float(config.get_setting("llm_temperature")),
        max_tokens=config.get_setting("llm_max_tokens"),
    ):
        new_text += chunk
        placeholder.markdown(new_text)

    st.session_state.story_elements.append({"type": "text", "content": new_text})
    st.session_state.story = get_concatenated_story_text(st.session_state.story_elements)
    placeholder.empty()
    st.rerun()


def _can_narrate_last_scene(speaker) -> bool:
    elements = st.session_state.story_elements
    if not elements or elements[-1]["type"] != "text":
        return False
    return not elements[-1].get("audio_path") and bool(speaker)


def _narrate_last_scene(tts, speaker):
    last_text = st.session_state.story_elements[-1]["content"]
    session_id = st.session_state.get("session_id", "anon")
    scene_index = len([el for el in st.session_state.story_elements if el["type"] == "text"]) - 1
    out_path = f"scene_{scene_index}_narration_{session_id}.wav"
    try:
        with st.spinner(f"Narrating scene with {speaker}..."):
            tts.synthesize_to_file(text=last_text, speaker=speaker, language="en", file_path=out_path)
        st.session_state.story_elements[-1]["audio_path"] = out_path
        st.rerun()
    except Exception as e:
        st.error(f"Error narrating scene: {e}")


def _generate_illustration(img, prompt: str):
    fallback_prompt = prompt
    if not prompt and st.session_state.story_elements:
        last = st.session_state.story_elements[-1]
        fallback_prompt = last["content"] if last["type"] == "text" else "A scene from the story."

    if not fallback_prompt:
        st.warning("Cannot generate image without some text.")
        return

    with st.spinner("Generating illustration..."):
        img_obj = img.generate_image(fallback_prompt)
        st.session_state.story_elements.append({"type": "image", "content": img_obj})
        st.rerun()
