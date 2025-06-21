def initialize_session_state():
    import streamlit as st
    from config import get_all_settings

    defaults = {
        "session_id": None,
        "builder_elements": {}, # Stores character, setting, plot, style
        "story_scenes": [],     # Stores generated text/image/audio scenes
        "story": "",
        "suggested_image_prompt": "", # For AI-suggested illustration prompts
        "suggested_text_prompt": "", # For AI-suggested text prompts
        "comic_layouts": [],    # Stores layout decisions for comic panels # Removed: "print_trigger": False, # For triggering the print dialog
    }

    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val