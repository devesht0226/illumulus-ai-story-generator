import streamlit as st
from .layout import central_box
import asyncio
import os
import json
import tempfile
from frontend.ai_story_ui.config import STORY_GENERATION_DEFAULTS
from only_agents.modules.pipeline.streamlit_pipeline_reflexion import run_stepwise_story_pipeline, StoryContext

# ✅ Correct path to shared temp file
TEMP_FILE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'temp_story_inputs.json'))

# ✅ Age bucketing function
def age_to_range(age):
    ranges = [
        (5, 10), (11, 15), (16, 20), (21, 25), (26, 30),
        (31, 35), (36, 40), (41, 45), (46, 50), (51, 55),
        (56, 60), (61, 200)
    ]
    for r in ranges:
        if r[0] <= age <= r[1]:
            return f"{r[0]}-{r[1]}" if r[1] != 200 else "60+"
    return "Unknown"

# ✅ Parse raw age string like "31-35" → 31
def parse_numeric_age_from_range(age_range_str):
    try:
        return int(age_range_str.split("-")[0])
    except Exception:
        return 11  # fallback

# ✅ Load shared inputs
def load_story_inputs():
    if os.path.exists(TEMP_FILE_PATH):
        with open(TEMP_FILE_PATH, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except Exception as e:
                print(f"[ERROR] Failed to load: {e}")
    return {}

def render_page():
    def content():
        temp_inputs = load_story_inputs()
        faces = temp_inputs.get("faces", [])
        first_face = faces[0] if faces else {}

        # ✅ Load all fields with fallback
        idea = temp_inputs.get('idea') or st.session_state.get('story_idea', '')
        genre = temp_inputs.get('genre') or st.session_state.get('genre_select', '')
        name = temp_inputs.get('char_name') or st.session_state.get('char_name', '')
        raw_age = first_face.get('age_range', '11-15')
        numeric_age = parse_numeric_age_from_range(raw_age)
        mapped_age = age_to_range(numeric_age)
        emotion = first_face.get('emotion', 'Happy').capitalize()

        # 🎨 Header
        st.markdown("<div style='font-size: 3rem; text-align: center;'>✅</div>", unsafe_allow_html=True)
        st.image("https://cdn-icons-png.flaticon.com/512/190/190411.png", width=64)
        st.markdown("<div class='illumulus-field-heading'>Confirm Your Details</div>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Story Idea:**")
            edited_idea = st.text_area("Story Idea", value=idea.strip(), key="edited_story_idea", height=100, label_visibility="collapsed")

            st.markdown("**Character Name(s):**")
            edited_name = st.text_input("Character Name", value=name, key="edited_name", label_visibility="collapsed")

        with col2:
            st.markdown("**Genre:**")
            genres = ["Fantasy", "Sci-Fi", "Mystery", "Drama", "Adventure", "Comedy"]
            edited_genre = st.selectbox("Genre", genres,
                index=genres.index(genre) if genre in genres else 0,
                key="edited_genre", label_visibility="collapsed")

        # ✅ Age & Emotion for all characters
        age_options = [
            "5-10", "11-15", "16-20", "21-25", "26-30",
            "31-35", "36-40", "41-45", "46-50", "51-55",
            "56-60", "60+"
        ]
        emotion_options = ["Happy", "Curious", "Scared", "Angry", "Surprised"]

        if faces:
            st.markdown("### 🧍 Character Details")
            for idx, face in enumerate(faces):
                col_age, col_emotion = st.columns([1, 1])
                with col_age:
                    raw_age = face.get("age_range", "11-15")
                    numeric_age = parse_numeric_age_from_range(raw_age)
                    mapped_age = age_to_range(numeric_age)
                    age_key = f"edited_age_{idx}"
                    st.selectbox(
                        f"Age (Person {idx+1})", age_options,
                        index=age_options.index(mapped_age) if mapped_age in age_options else 1,
                        key=age_key
                    )
                with col_emotion:
                    raw_emotion = face.get("emotion", "Happy").capitalize()
                    emotion_key = f"edited_emotion_{idx}"
                    st.selectbox(
                        f"Emotion (Person {idx+1})", emotion_options,
                        index=emotion_options.index(raw_emotion) if raw_emotion in emotion_options else 0,
                        key=emotion_key
                    )

        st.markdown('<div style="display: flex; justify-content: center; align-items: center; margin-top: 2rem;">', unsafe_allow_html=True)

        progress_placeholder = st.empty()

        if st.button("Generate Story", key="generate_story", use_container_width=False):
            def stream_progress(msg):
                progress_placeholder.info(msg)

            with st.spinner("Crafting your unique story... This may take a moment."):

                if not edited_idea:
                    st.error("Please enter a story idea first!")
                    return
                if not edited_genre:
                    st.error("Please select a genre first!")
                    return

                session_uuid = st.session_state.get('myuuid')
                if not session_uuid:
                    st.error("Session ID is missing. Please refresh and try again.")
                    return

                # ✏️ Update faces with edited age and emotion
                for idx, face in enumerate(faces):
                    age_key = f"edited_age_{idx}"
                    emotion_key = f"edited_emotion_{idx}"
                    new_age = st.session_state.get(age_key, face.get("age_range", "11-15"))
                    new_emotion = st.session_state.get(emotion_key, face.get("emotion", "Happy"))
                    face["age_range"] = new_age
                    face["emotion"] = new_emotion

                # 📝 Update and save the temp_inputs
                temp_inputs["faces"] = faces
                temp_inputs["idea"] = edited_idea
                temp_inputs["genre"] = edited_genre
                temp_inputs["char_name"] = edited_name
                with open(TEMP_FILE_PATH, "w", encoding="utf-8") as f:
                    json.dump(temp_inputs, f, indent=2)

                # 🚀 Use first character's values for pipeline input
                first_age = st.session_state.get("edited_age_0", "11-15")
                first_emotion = st.session_state.get("edited_emotion_0", "Happy")

                st.session_state['uuid'] = session_uuid
                st.session_state['pending_story_idea'] = edited_idea
                st.session_state['pending_genre'] = edited_genre
                st.session_state['pending_age'] = first_age
                st.session_state['pending_emotion'] = first_emotion
                st.session_state['pending_name'] = edited_name

                try:
                    ctx = StoryContext(
                        uuid=session_uuid,
                        idea=edited_idea,
                        genre=edited_genre,
                        tone=first_emotion,
                        audience=first_age,
                        uploaded_background=None,
                        uploaded_personas=None,
                        human_feedback_text="",
                        max_tokens=STORY_GENERATION_DEFAULTS.get('max_tokens', 2000),
                        temperature=STORY_GENERATION_DEFAULTS.get('temperature', 0.7),
                        top_p=STORY_GENERATION_DEFAULTS.get('top_p', 0.9),
                        freq_penalty=STORY_GENERATION_DEFAULTS.get('freq_penalty', 0.0),
                        pres_penalty=STORY_GENERATION_DEFAULTS.get('pres_penalty', 0.0)
                    )
                    result = asyncio.run(run_stepwise_story_pipeline(
                        ctx,
                        progress_callback=stream_progress
                    ))
                    st.session_state['story_generation_started'] = True
                    st.session_state.page_idx = 4
                    st.rerun()
                except Exception as e:
                    st.error(f"An error occurred during story generation: {e}")

        st.markdown('</div>', unsafe_allow_html=True)

    central_box(content)
