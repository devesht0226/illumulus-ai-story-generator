import streamlit as st
from .layout import central_box
import asyncio
import os
import json
import tempfile
import re
from frontend.ai_story_ui.config import STORY_GENERATION_DEFAULTS
from only_agents.modules.pipeline.streamlit_pipeline_reflexion import run_stepwise_story_pipeline

TEMP_FILE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'temp_story_inputs.json'))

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

def parse_numeric_age_from_range(age_range_str):
    try:
        return int(age_range_str.split("-")[0])
    except Exception:
        return 11

def load_story_inputs():
    if os.path.exists(TEMP_FILE_PATH):
        with open(TEMP_FILE_PATH, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except Exception as e:
                print(f"[ERROR] Failed to load: {e}")
    return {}

def save_first_person_details(idea, genre, age, emotion, name):
    data = {
        "idea": idea,
        "genre": genre,
        "age": age,
        "emotion": emotion,
        "char_name": name
    }
    with open(TEMP_FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def render_page():
    def content():
        temp_inputs = load_story_inputs()
        faces = temp_inputs.get("faces", [])
        first_face = faces[0] if faces else {}

        idea = temp_inputs.get('idea') or st.session_state.get('story_idea', '')
        genre = temp_inputs.get('genre') or st.session_state.get('genre_select', '')
        raw_age = first_face.get('age_range', '25-30')
        numeric_age = parse_numeric_age_from_range(raw_age)
        mapped_age = age_to_range(numeric_age)
        emotion = first_face.get('emotion', 'Happy').capitalize()

        st.markdown("""
        <style>
        .square-icon {
            display: block;
            margin: 0 auto 1rem auto;
            border-radius: 0 !important;
        }
        </style>
        """, unsafe_allow_html=True)
        st.markdown('<img src="https://cdn-icons-png.flaticon.com/512/190/190411.png" width="64" class="square-icon">', unsafe_allow_html=True)
        st.markdown("<div class='illumulus-field-heading'>Confirm Your Details</div>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Story Idea:**")
            edited_idea = st.text_area("Story Idea", value=idea.strip(), key="edited_story_idea", height=100, label_visibility="collapsed")

            st.markdown("**Character Name(s):**")
            name = temp_inputs.get('char_name') or st.session_state.get('char_name', '')
            edited_name = st.text_input("Character Name", value=name, key="edited_name", label_visibility="collapsed")

        with col2:
            st.markdown("**Genre:**")
            genres = ["Fantasy", "Sci-Fi", "Mystery", "Drama", "Adventure", "Comedy"]
            edited_genre = st.selectbox("Genre", genres,
                index=genres.index(genre) if genre in genres else 0,
                key="edited_genre", label_visibility="collapsed")

        age_options = [
            "5-10", "11-15", "16-20", "21-25", "26-30",
            "31-35", "36-40", "41-45", "46-50", "51-55",
            "56-60", "60+"
        ]
        emotion_options = ["Happy", "Curious", "Scared", "Angry", "Surprised", "Neutral", "Sad"]

        col_age, col_emotion = st.columns([1, 1])
        with col_age:
            st.markdown("**Age:**")
            edited_age = st.selectbox("Age", age_options,
                index=age_options.index(mapped_age) if mapped_age in age_options else 4,
                key="edited_age", label_visibility="collapsed")
        with col_emotion:
            st.markdown("**Emotion:**")
            edited_emotion = st.selectbox("Emotion", emotion_options,
                index=emotion_options.index(emotion) if emotion in emotion_options else 0,
                key="edited_emotion", label_visibility="collapsed")

        st.markdown('<div style="display: flex; justify-content: center; align-items: center; margin-top: 2rem;">', unsafe_allow_html=True)

        if st.button("Generate Story", key="generate_story", use_container_width=False):
            with st.spinner("Crafting your unique story... This may take a moment."):

                if not edited_idea:
                    st.error("Please enter a story idea first!")
                    return
                if not edited_genre:
                    st.error("Please select a genre first!")
                    return

                save_first_person_details(edited_idea, edited_genre, edited_age, edited_emotion, edited_name)

                session_uuid = st.session_state.get('myuuid')
                if not session_uuid:
                    st.error("Session ID is missing. Please refresh and try again.")
                    return

                st.session_state['uuid'] = session_uuid
                st.session_state['pending_story_idea'] = edited_idea
                st.session_state['pending_genre'] = edited_genre
                st.session_state['pending_age'] = edited_age
                st.session_state['pending_emotion'] = edited_emotion

                try:
                    from only_agents.modules.pipeline.streamlit_pipeline_reflexion import StoryContext
                    
                    progress_placeholder = st.empty()
                    background_placeholder = st.empty()
                    personas_placeholder = st.empty()
                    draft_placeholder = st.empty()
                    reflexion_placeholder = st.empty()
                    
                    story_ctx = StoryContext(
                        uuid=session_uuid,
                        idea=edited_idea,
                        genre=edited_genre,
                        tone=edited_emotion,
                        audience=edited_age,
                        character_name=edited_name,
                        uploaded_background=None,
                        uploaded_personas=None,
                        human_feedback_text="",
                        max_tokens=STORY_GENERATION_DEFAULTS.get('max_tokens', 2000),
                        temperature=STORY_GENERATION_DEFAULTS.get('temperature', 0.7),
                        top_p=STORY_GENERATION_DEFAULTS.get('top_p', 0.9),
                        freq_penalty=STORY_GENERATION_DEFAULTS.get('freq_penalty', 0.0),
                        pres_penalty=STORY_GENERATION_DEFAULTS.get('pres_penalty', 0.0)
                    )
                    
                    def stream_progress(msg, background=None, personas=None, outline=None, draft=None, improved_story=None):
                        progress_placeholder.info(f"✨ {msg}")

                        if background:
                            background_snippet = background.split('.')[0] + "..."
                            background_placeholder.markdown(f"**Background:**\n{background_snippet}")

                        if personas:
                            lines = personas.split('\n')

                            # Fallbacks from story context
                            name = story_ctx.character_name or "Unknown"
                            age = story_ctx.audience or "Unknown"
                            role = f"Protagonist ({story_ctx.genre})"

                            for line in lines:
                                line = line.strip()
                                name_match = re.match(r"[*\-]\s+\*\*Name\*\*:\s*(.*)", line)
                                age_match = re.match(r"[*\-]\s+\*\*Age\*\*:\s*(.*)", line)
                                role_match = re.match(r"[*\-]\s+\*\*Role\*\*:\s*(.*)", line)
                                if name_match:
                                    name = name_match.group(1).strip()
                                elif age_match:
                                    age = age_match.group(1).strip()
                                elif role_match:
                                    role = role_match.group(1).strip()
                                    break

                            personas_placeholder.markdown(f"**Persona:**\n- **Name**: {name}\n- **Age**: {age}\n- **Role**: {role}")

                        if draft:
                            import json
                            try:
                                data = json.loads(draft)
                                if isinstance(data, dict) and 'scenes' in data and data['scenes']:
                                    paras = data['scenes'][0].get('paragraphs', [])[:2]
                                    summary = '\n\n'.join(paras)[:600]
                                    draft_placeholder.markdown(f"**Draft Summary:**\n{summary}")
                            except:
                                draft_placeholder.markdown("**Draft Summary:**\n" + draft.split('\n')[0])

                        if improved_story:
                            import json
                            try:
                                data = json.loads(improved_story)
                                titles = [scene.get('title', '') for scene in data.get('scenes', []) if 'title' in scene]
                                summary = '\n'.join(titles[:3])
                                reflexion_placeholder.markdown(f"**Revised Story Overview:**\n{summary}")
                            except:
                                reflexion_placeholder.markdown("**Revised Story Overview:**\n" + improved_story.split('\n')[0])
                    
                    result = asyncio.run(run_stepwise_story_pipeline(story_ctx, stream_progress))
                    st.session_state['story_generation_started'] = True
                    st.session_state.page_idx = 4
                    getattr(st, "rerun", st.experimental_rerun)()
                except Exception as e:
                    st.error(f"An error occurred during story generation: {e}")

        st.markdown('</div>', unsafe_allow_html=True)

    central_box(content)
