import streamlit as st

def render_narrator(tts):
    st.header("🔊 Narrator")

    story_text = st.session_state.get("story", "")
    if not story_text:
        st.info("Generate a story first.")
        return

    speakers = []
    try:
        speakers = tts.list_speakers()
    except Exception as e:
        st.error(f"Could not retrieve speakers: {e}")

    speaker = st.selectbox("Speaker", speakers, index=0) if speakers else None
    can_generate = bool(speakers)

    if st.button("Generate & Play", disabled=not can_generate):
        if not speaker:
            st.error("Select a speaker first.")
            return

        session_id = st.session_state.get("session_id", "anon")
        out_path = f"narration_{session_id}.wav"
        try:
            tts.synthesize_to_file(
                text=story_text,
                speaker=speaker,
                language="en",
                file_path=out_path,
            )
            st.audio(out_path)
        except Exception as e:
            st.error(f"Narration failed: {e}")