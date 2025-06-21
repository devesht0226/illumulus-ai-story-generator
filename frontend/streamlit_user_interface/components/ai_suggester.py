# components/ai_suggester.py
import streamlit as st
from llm_client import LLMClient

def get_last_text_scene():
    """Finds the most recent text block in the story scenes.""" # No changes needed in this file
    for scene in reversed(st.session_state.get("story_scenes", [])):
        if scene.get("type") == "text":
            return scene.get("content")
    return None

def render_prompt_suggester(llm: LLMClient):
    """
    Renders a button that uses the LLM to generate a concise image prompt
    from the last text scene and stores it in the session state.
    """
    last_text = get_last_text_scene()

    if st.button(
        "✨ Suggest Prompt from Last Scene",
        key="suggest_prompt_button",
        disabled=not last_text,
        help="Let the AI create an illustration prompt based on your last story scene.",
        use_container_width=True
    ):
        with st.spinner("🤖 Asking the AI for a prompt idea..."):
            system_prompt = "You are an expert at creating concise, descriptive prompts for a text-to-image AI model. Based on the user's story text, generate a single, powerful prompt that captures the main visual elements of the scene. The prompt should be a single sentence or a comma-separated list of keywords."
            user_prompt = f"Here is the story scene:\n\n---\n{last_text}\n---\n\nGenerate an image prompt for this scene."
            
            # Combine prompts into one, following the app's pattern
            full_prompt = f"{system_prompt}\n\n{user_prompt}"
            messages = [{"role": "user", "content": full_prompt}]

            # Call the correct streaming method and join the results
            response_stream = llm.stream_chat(messages, max_tokens=100)
            response = "".join(list(response_stream))
            
            st.session_state.suggested_image_prompt = response.strip()
            st.toast("✨ Prompt suggestion ready!", icon="💡")

def render_text_suggester(llm: LLMClient):
    """
    Renders a button that uses the LLM to suggest the next scene's text
    based on the last scene and stores it in the session state.
    """
    last_text = get_last_text_scene()

    if st.button(
        "✨ Suggest What Happens Next",
        key="suggest_text_button",
        disabled=not last_text,
        help="Let the AI suggest the next part of your story.",
        use_container_width=True
    ):
        with st.spinner("🤖 Asking the AI for a story idea..."):
            system_prompt = "You are a creative writing assistant. Based on the user's last story scene, suggest a short, compelling description of what could happen next. Your suggestion should be a single paragraph that continues the story."
            user_prompt = f"Here is the last scene:\n\n---\n{last_text}\n---\n\nSuggest what happens next."
            
            full_prompt = f"{system_prompt}\n\n{user_prompt}"
            messages = [{"role": "user", "content": full_prompt}]

            response_stream = llm.stream_chat(messages, max_tokens=150) # Allow for a slightly longer response
            response = "".join(list(response_stream))
            
            st.session_state.suggested_text_prompt = response.strip()
            st.toast("✨ Story suggestion ready!", icon="💡")