# File: pages/feedback.py
import streamlit as st
from modules.db.models import SessionRepository

def main():
    st.title("Feedback")
    session_id = st.session_state.get('session_id')
    rating = st.slider("Rate the story", 1, 5, key="rating")
    comments = st.text_area("Comments", key="comments")
    if st.button("Submit Feedback"):
        repo = SessionRepository()
        repo.save_feedback(session_id=session_id, rating=rating, comments=comments)
        st.success("Thank you for your feedback!")

if __name__ == '__main__':
    main()

