def initialize_session_state():
    import streamlit as st
    from config import get_all_settings

    defaults = {
        "session_id": None,
        "builder_elements": {}, # Stores character, setting, plot, style
        "story_scenes": [],     # Stores generated text/image/audio scenes
        "story": "",
    }

    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val