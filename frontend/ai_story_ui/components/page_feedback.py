import streamlit as st
from .layout import central_box

def render_page():
    def content():
        st.markdown("<div style='font-size: 3rem; text-align: center;'>⭐</div>", unsafe_allow_html=True)
        st.image("https://cdn-icons-png.flaticon.com/512/1828/1828884.png", width=64)
        st.markdown("<div class='illumulus-field-heading'>Rate Your Story</div>", unsafe_allow_html=True)
        st.markdown("### Empathy")
        st.radio("Empathy Rating", ["1 (Low)", "2 (Medium)", "3 (High)"], key="rate_empathy", horizontal=True, label_visibility="collapsed")
        st.markdown("### Engagement")
        st.radio("Engagement Rating", ["1 (Low)", "2 (Medium)", "3 (High)"], key="rate_engagement", horizontal=True, label_visibility="collapsed")
        st.markdown("### Surprise")
        st.radio("Surprise Rating", ["1 (Low)", "2 (Medium)", "3 (High)"], key="rate_surprise", horizontal=True, label_visibility="collapsed")
        st.text_area("Share your thoughts...", key="feedback_text")
        with st.container():
            st.markdown('<div class="green-btn">', unsafe_allow_html=True)
            if st.button("Submit Feedback", key="submit_feedback"):
                st.success("Thank you for your feedback!")
            if st.button("Print Your Story", key="print_story"):
                st.info("Printing your story... (placeholder)")
            st.markdown('</div>', unsafe_allow_html=True)
    central_box(content) 