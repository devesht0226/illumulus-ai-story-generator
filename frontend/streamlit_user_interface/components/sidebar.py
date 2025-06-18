# components/sidebar.py

import streamlit as st
import uuid
import database


def sidebar():
    st.sidebar.title("ILLUMULS 2025")
    st.sidebar.markdown("---")

    if st.sidebar.button("New Session"):
        session_id = str(uuid.uuid4())
        database.create_session_in_db(session_id)
        st.session_state.session_id = session_id
        st.session_state.story_elements = []
        st.session_state.story = ""

    sid = st.session_state.get("session_id")
    if sid:
        st.sidebar.success(f"Session: {sid[:8]}...")
    else:
        st.sidebar.warning("No session. Create one.")

    st.session_state.setdefault("story_elements", [])
    st.session_state.setdefault("story", "")
