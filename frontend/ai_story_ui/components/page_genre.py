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
        st.markdown("<div style='font-size: 3rem; text-align: center;'>📚</div>", unsafe_allow_html=True)
        st.markdown("<div class='illumulus-field-heading'>Choose Your Genre</div>", unsafe_allow_html=True)
        genres = ["Fantasy", "Sci-Fi", "Mystery", "Drama", "Adventure", "Comedy"]
        if "genre_select" not in st.session_state:
            st.session_state.genre_select = genres[0]
        cols = st.columns(3)
        for i, genre in enumerate(genres):
            with cols[i % 3]:
                if st.session_state.genre_select == genre:
                    st.button(genre, key=f"genre_btn_{genre}", disabled=True, use_container_width=True)
                else:
                    if st.button(genre, key=f"genre_btn_{genre}", use_container_width=True):
                        st.session_state.genre_select = genre
        st.markdown("<br>", unsafe_allow_html=True)
        # Centered Next button
        st.markdown('<div style="display: flex; justify-content: center; align-items: center; margin-top: 2rem;">', unsafe_allow_html=True)
        if st.button("Next ➡️", key="genre_next", use_container_width=False):
            save_story_inputs(genre=st.session_state.genre_select)
            st.session_state.page_idx = 3
            getattr(st, "rerun", st.experimental_rerun)()
        st.markdown('</div>', unsafe_allow_html=True)
    central_box(content) 