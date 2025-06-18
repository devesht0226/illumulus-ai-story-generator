def initialize_session_state():
    import streamlit as st

    defaults = {
        "session_id": None,
        "story_elements": [],
        "story": "",
    }

    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val