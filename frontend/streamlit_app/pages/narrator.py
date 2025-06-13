# File: pages/narrator.py
import streamlit as st

def main():
    st.title("Narrator")
    audio = st.session_state.get('story_audio', None)
    if not audio:
        st.info("No narration available. Generate the story first.")
        return
    st.audio(audio, format='audio/wav')

if __name__ == '__main__':
    main()
