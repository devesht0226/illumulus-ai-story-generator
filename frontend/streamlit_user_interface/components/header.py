# components/header.py

import streamlit as st
import database
from .style_utils import get_lego_separator_html

def header():
    # If a session is active, show a more detailed header
    if st.session_state.get("session_id"):
        scene_count = len(st.session_state.get("story_scenes", []))
        
        # Calculate word count
        story_text = " ".join([
            scene['content'] for scene in st.session_state.get("story_scenes", []) if scene.get('type') == 'text'
        ])
        word_count = len(story_text.split())

        cols = st.columns([2, 1, 1, 1])
        with cols[0]:
            st.title("ILLUMULUS Storytelling Studio")
        with cols[1]:
            st.metric("Total Stories", database.count_stories())
        with cols[2]:
            st.metric("Scenes", scene_count)
        with cols[3]:
            st.metric("Words", word_count)
    else: # Default header for when no session is active
        cols = st.columns([3, 1])
        with cols[0]:
            st.header("ILLUMULUS Storytelling Studio")
        with cols[1]:
            st.metric("Total Stories", database.count_stories())

    st.markdown(get_lego_separator_html(), unsafe_allow_html=True)
