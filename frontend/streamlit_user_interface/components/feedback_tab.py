import streamlit as st
import database
from utils.ui_helpers import render_comic_book_style
from .style_utils import get_lego_separator_html
# No changes needed in this file
def render_feedback():
    st.title("💬 Feedback Workshop")
    st.markdown("Help us improve the studio or suggest what should happen next in your story!")

    session_id = st.session_state.get("session_id")

    if not session_id:
        st.warning("Start a session first to provide feedback on a story.")
        return

    # --- Story Review Section ---
    if st.session_state.get("story_scenes"):
        with st.expander("🔍 Review Your Story", expanded=False):
            render_comic_book_style(st.session_state.story_scenes)
    else:
        st.info("You haven't built any story scenes yet. Go to the 'Scene' tab to get started!")

    st.markdown(get_lego_separator_html(), unsafe_allow_html=True)

    # --- Feedback Form ---
    with st.expander("📝 Provide Your Feedback", expanded=True):
        st.subheader("Rate Your Experience")
        col1, col2, col3 = st.columns(3)
        with col1:
            engagement = st.slider("Engagement", 1, 3, 2, help="How engaging was the story?")
        with col2:
            surprise = st.slider("Surprise", 1, 3, 2, help="How surprising were the plot twists?")
        with col3:
            empathy = st.slider("Empathy", 1, 3, 2, help="How much did you connect with the characters?")

        st.subheader("Written Feedback")
        comment = st.text_area(
            "Your comment or suggestion:",
            placeholder="e.g., 'The image generation was great!' or 'Next, the knight should find a hidden passage...'",
            height=150,
            key="feedback_comment_area"
        )
        if st.button("Submit Feedback", use_container_width=True, key="submit_feedback_button"):
            story_text = st.session_state.get("story", "")
            ratings = {"engagement": engagement, "surprise": surprise, "empathy": empathy}
            
            ok = database.save_comprehensive_feedback(session_id=session_id, story_segment=story_text, ratings=ratings, comment=comment)
            if ok:
                st.success("Thank you! Your feedback has been submitted.")
            else:
                st.error("Sorry, there was an error saving your feedback.")