import streamlit as st
from .layout import central_box
import os
import json

# Use temp file in ai_story_ui folder
TEMP_FILE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'temp_story_inputs.json'))

def save_story_inputs(idea=None, genre=None):
    temp_path = TEMP_FILE_PATH
    data = {}
    if os.path.exists(temp_path):
        with open(temp_path, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except Exception:
                data = {}
    if idea is not None:
        data["idea"] = idea
    if genre is not None:
        data["genre"] = genre
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(data, f)

def render_page():
    def content():
        st.markdown("<div style='font-size: 3rem; text-align: center;'>💡</div>", unsafe_allow_html=True)
        st.image("https://cdn-icons-png.flaticon.com/512/616/616490.png", width=64)
        st.markdown("<div class='illumulus-field-heading'>Begin Your Story Journey</div>", unsafe_allow_html=True)
        idea = st.text_area("Story Idea", placeholder="Enter your story idea…", key="story_idea", height=180, label_visibility="collapsed")
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Centered Next button
        st.markdown('<div style="display: flex; justify-content: center; align-items: center; margin-top: 2rem;">', unsafe_allow_html=True)
        if st.button("Next ➡️", key="idea_next", use_container_width=False):
            save_story_inputs(idea=idea)
            st.session_state.page_idx = 1  # Camera & Character page
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    central_box(content) 