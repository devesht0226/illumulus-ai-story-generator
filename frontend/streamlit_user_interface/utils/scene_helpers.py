import streamlit as st
import config
from .ui_helpers import get_concatenated_story_text, lego_spinner, _generate_comic_layouts

def generate_initial_scene(llm, builder_elements):
    """Generates the first scene of the story based on builder elements."""
    character_desc = builder_elements.get("characters", "Not defined.")
    setting_desc = builder_elements.get("setting", "Not defined.")
    plot_outline = builder_elements.get("plot", "Not defined.")
    style_guide = builder_elements.get("style", "Not defined.")

    prompt = f"""
    You are a master storyteller. Write a compelling opening paragraph for a story with the following elements. This is the very beginning of the story.

    - Characters: {character_desc}
    - Setting: {setting_desc}
    - Plot Outline: {plot_outline}
    - Writing Style: {style_guide}

    Begin the story now.
    """
    
    messages = [{"role": "user", "content": prompt}]
    
    with lego_spinner("Assembling your story's opening scene..."):
        new_text = ""
        for chunk in llm.stream_chat(
            messages,
            temperature=float(config.get_setting("llm_temperature")),
            max_tokens=int(config.get_setting("llm_max_tokens"))
        ):
            new_text += chunk
        
        if new_text:
            st.session_state.story_scenes = [] # Clear existing scenes for initial generation
            st.session_state.story_scenes.append({"type": "text", "content": new_text})
            st.session_state.story = get_concatenated_story_text(st.session_state.story_scenes)
            _generate_comic_layouts() # Generate layouts for the new scene
            st.experimental_rerun()

def construct_llm_prompt(builder_elements, current_story, user_prompt):
    """Constructs a prompt for the LLM, including builder elements and current story context."""
    character_desc = builder_elements.get("characters", "Not defined.")
    setting_desc = builder_elements.get("setting", "Not defined.")
    plot_outline = builder_elements.get("plot", "Not defined.")
    style_guide = builder_elements.get("style", "Not defined.")

    return f"""
    Continue the story based on the following elements and the current story so far:

    Characters: {character_desc}
    Setting: {setting_desc}
    Plot Outline: {plot_outline}
    Writing Style: {style_guide}

    Current Story:
    {current_story}

    Next Scene: {user_prompt}
    """

def add_scene_text(llm, prompt: str):
    """Generates and adds a new text scene to the story."""
    if not prompt:
        st.warning("Please write what happens next.")
        return

    current_story = get_concatenated_story_text(st.session_state.story_scenes)
    llm_prompt = construct_llm_prompt(st.session_state.builder_elements, current_story, prompt)
    messages = [{"role": "user", "content": llm_prompt}]

    placeholder = st.empty()
    new_text = ""
    
    with lego_spinner("Building the next part of your story..."):
        for chunk in llm.stream_chat(
            messages,
            temperature=float(config.get_setting("llm_temperature")),
            max_tokens=int(config.get_setting("llm_max_tokens")),
        ):
            new_text += chunk
            placeholder.markdown(new_text + " ▌")

    placeholder.empty()
    st.session_state.story_scenes.append({"type": "text", "content": new_text})
    st.session_state.story = get_concatenated_story_text(st.session_state.story_scenes)
    _generate_comic_layouts() # Generate layouts for the new scene
    st.experimental_rerun()

def undo_last_build():
    """Removes the last element from the story_scenes list."""
    if st.session_state.story_scenes:
        st.session_state.story_scenes.pop()
        st.session_state.story = get_concatenated_story_text(st.session_state.story_scenes)
        _generate_comic_layouts() # Regenerate layouts after undo
        st.experimental_rerun()

@st.cache_data(show_spinner=False)
def get_narrator_speakers(_tts_client):
    """Fetches and caches the list of available TTS speakers."""
    try:
        return _tts_client.list_speakers()
    except Exception as e:
        st.error(f"Could not retrieve narrator voices: {e}")
        return []

def can_narrate_last_scene(speaker) -> bool:
    """Checks if the last scene can be narrated."""
    elements = st.session_state.story_scenes
    if not elements or elements[-1]["type"] != "text":
        return False
    return not elements[-1].get("audio_path") and bool(speaker)

def narrate_last_scene(tts, speaker):
    """Generates audio for the last text scene."""
    last_scene_index = len(st.session_state.story_scenes) - 1
    last_text = st.session_state.story_scenes[last_scene_index]["content"]
    session_id = st.session_state.get("session_id", "anon")
    out_path = f"scene_{last_scene_index}_narration_{session_id}.wav"
    
    try:
        with lego_spinner(f"Recording narration with {speaker}'s voice...", icon="🎤"):
            tts.synthesize_to_file(text=last_text, speaker=speaker, language="en", file_path=out_path)
        st.session_state.story_scenes[last_scene_index]["audio_path"] = out_path
        # Set the flag to autoplay this specific scene's audio on the next run
        st.session_state.autoplay_audio_scene_index = last_scene_index
        _generate_comic_layouts() # Regenerate layouts to update narration icon status
        st.experimental_rerun()
    except Exception as e:
        st.error(f"Error narrating scene: {e}")

def generate_illustration(llm, img, prompt: str):
    """Generates an illustration for a scene."""
    fallback_prompt = prompt
    if not prompt and st.session_state.story_scenes:
        last = st.session_state.story_scenes[-1]
        fallback_prompt = last["content"] if last["type"] == "text" else "A scene from the story."

    if not fallback_prompt:
        st.warning("Cannot generate image without some text.")
        return

    # Get the selected style from config
    image_style = config.get_setting("default_image_style")

    print(f"🎨 [DEBUG-1] Generating illustration with prompt: '{fallback_prompt}' and style: '{image_style}'")

    generated_lore = ""
    try:
        with lego_spinner("Painting a picture of your scene...", icon="🎨"):
            img_obj = img.generate_image(fallback_prompt, style=image_style)

        # Generate surprising lore using LLM
        with lego_spinner("Crafting a hidden secret...", icon="✨"):
            # Provide context to the LLM for better lore generation
            story_context = get_concatenated_story_text(st.session_state.story_scenes)
            builder_context = st.session_state.builder_elements

            lore_prompt = f"""
            Based on the following image description and story context, generate a single, short, curious, and surprising secret detail or piece of hidden lore that could be associated with this scene. Make it intriguing and unexpected. Do not reveal major plot points, but hint at something deeper. Keep it to one sentence, maximum 20 words.

            Image Description: "{fallback_prompt}"

            Story Context:
            {story_context}

            Builder Elements:
            Characters: {builder_context.get('characters', 'N/A')}
            Setting: {builder_context.get('setting', 'N/A')}
            Plot: {builder_context.get('plot', 'N/A')}
            Style: {builder_context.get('style', 'N/A')}

            Hidden Lore:
            """
            messages = [{"role": "user", "content": lore_prompt}]
            generated_lore = "".join(llm.stream_chat(messages, max_tokens=20, temperature=0.8)).strip()

            scene_data = {"type": "image", "content": img_obj, "lore": generated_lore}
            st.session_state.story_scenes.append(scene_data)
            _generate_comic_layouts() # Generate layouts for the new scene
            st.experimental_rerun()
    except (ValueError, IOError) as e:
        st.error(f"🎨 Could not generate illustration: {e}")
        st.error("This might be due to a temporary issue with the image generation service. Please try again.")