import streamlit as st
import database

def render_feedback():
    st.header("💬 Feedback & Branching")
    session_id = st.session_state.get("session_id")

    if not session_id:
        st.warning("Start a session first.")
        return

    story_text = st.session_state.get("story", "")
    if story_text:
        st.markdown(f"**Regarding story:**\n> {story_text[:200]}...")
    else:
        st.info("No active story yet.")

    with st.expander("Submit feedback or branch", expanded=True):
        comment = st.text_area("Your comment:")
        if st.button("Submit"):
            if not comment:
                st.warning("Please provide a comment.")
                return
            ok = database.save_story_feedback(
                session_id=session_id,
                story_segment=story_text,
                comment=comment
            )
            if ok:
                st.success("Saved. Thank you!")
            else:
                st.error("Failed to save feedback.")