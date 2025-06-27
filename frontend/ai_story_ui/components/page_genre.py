import streamlit as st
from .layout import central_box

def render_page():
    def content():
        st.markdown("<div style='font-size: 3rem; text-align: center;'>📚</div>", unsafe_allow_html=True)
        st.image("https://cdn-icons-png.flaticon.com/512/29/29302.png", width=64)
        st.markdown("<div class='illumulus-field-heading'>Choose Your Genre</div>", unsafe_allow_html=True)
        genres = ["Fantasy", "Sci-Fi", "Mystery", "Drama", "Adventure", "Comedy"]
        if "genre_select" not in st.session_state:
            st.session_state.genre_select = genres[0]
        cols = st.columns(3)
        for i, genre in enumerate(genres):
            with cols[i % 3]:
                card_style = f"""
                    border-radius: 12px; border: 2px solid {'#22bb33' if st.session_state.genre_select == genre else '#eee'};
                    background: {'#eaffea' if st.session_state.genre_select == genre else '#fafafa'};
                    color: #222; padding: 1.2rem 0.5rem; margin-bottom: 1rem;
                    text-align: center; font-weight: bold; cursor: pointer; box-shadow: 0 2px 8px rgba(0,0,0,0.04);
                """
                if st.button(genre, key=f"genre_card_{genre}", help=f"Select {genre}", use_container_width=True):
                    st.session_state.genre_select = genre
                st.markdown(f'<div style="{card_style}">{genre}</div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        with st.container():
            st.markdown('<div class="green-btn" style="display: flex; justify-content: center;">', unsafe_allow_html=True)
            if st.button("Next ➡️", key="genre_next"):
                st.session_state.page_idx = 3
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
    central_box(content) 