import streamlit as st
from .layout import central_box

def star_rating(label, key):
    st.markdown(f"<div style='margin-bottom: 0.5rem;'><b>{label}</b></div>", unsafe_allow_html=True)
    cols = st.columns(5)
    if key not in st.session_state:
        st.session_state[key] = 0
    for i in range(1, 6):
        star = "⭐" if i <= st.session_state[key] else "☆"
        if cols[i-1].button(star, key=f"{key}_star_{i}"):
            st.session_state[key] = i
    st.markdown(f"<div style='margin-bottom: 1rem; color: #888;'>Selected: {st.session_state[key]} star(s)</div>", unsafe_allow_html=True)

def render_page():
    def content():
        st.markdown("<div style='font-size: 3rem; text-align: center;'>⭐</div>", unsafe_allow_html=True)
        st.image("https://cdn-icons-png.flaticon.com/512/1828/1828884.png", width=64)
        st.markdown("<div class='illumulus-field-heading'>Rate Your Story</div>", unsafe_allow_html=True)
        star_rating("Empathy", "rate_empathy")
        star_rating("Engagement", "rate_engagement")
        star_rating("Surprise", "rate_surprise")
        st.text_area("Share your thoughts...", key="feedback_text")
        with st.container():
            st.markdown('<div class="green-btn" style="display: flex; justify-content: center;">', unsafe_allow_html=True)
            if st.button("Submit & Print", key="submit_print"):
                st.success("Thank you for your feedback!")
                st.info("Printing your story... (placeholder)")
                st.session_state.page_idx = 0
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
    central_box(content) 