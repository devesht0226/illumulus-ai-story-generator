import streamlit as st
from .layout import central_box
import asyncio
import sys
import os
import json
from frontend.ai_story_ui.config import STORY_GENERATION_DEFAULTS
# Import the refactored pipeline and its data classes
from only_agents.modules.pipeline.streamlit_pipeline_reflexion import run_stepwise_story_pipeline, StoryContext, StoryResult
# Use temp file in ai_story_ui folder
TEMP_FILE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'temp_story_inputs.json'))

def load_story_inputs():
    temp_path = TEMP_FILE_PATH
    if os.path.exists(temp_path):
        with open(temp_path, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except Exception:
                return {"idea": "", "genre": ""}
    return {"idea": "", "genre": ""}

def render_page():
    def content():
        # Load from temp file first
        temp_inputs = load_story_inputs()
        idea = temp_inputs.get('idea', '')
        genre = temp_inputs.get('genre', '')
        # Fallbacks if temp file is missing
        if not idea:
            idea = st.session_state.get('story_idea', '')
            if not idea:
                params = st.query_params
                idea = params.get('story_idea', '')
        if not genre:
            genre = st.session_state.get('genre_select', '')
        age = st.session_state.get('char_age', '11–15')
        emotion = st.session_state.get('char_expression', 'Happy')
        name = st.session_state.get('char_name', '')
        
        st.markdown("<div style='font-size: 3rem; text-align: center;'>✅</div>", unsafe_allow_html=True)
        st.image("https://cdn-icons-png.flaticon.com/512/190/190411.png", width=64)
        st.markdown("<div class='illumulus-field-heading'>Confirm Your Details</div>", unsafe_allow_html=True)
        
        # Editable fields in a grid layout
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Story Idea:**")
            edited_idea = st.text_area("Story Idea", value=idea, key="edited_story_idea", height=100, label_visibility="collapsed")
            
            st.markdown("**Character Name:**")
            edited_name = st.text_input("Character Name", value=name, key="edited_name", label_visibility="collapsed")
            
            st.markdown("**Age Range:**")
            age_options = ["5–10", "11–15", "16–20", "21–30", "31+"]
            edited_age = st.selectbox("Age Range", age_options, index=age_options.index(age) if age in age_options else 1, key="edited_age", label_visibility="collapsed")
        
        with col2:
            st.markdown("**Genre:**")
            genres = ["Fantasy", "Sci-Fi", "Mystery", "Drama", "Adventure", "Comedy"]
            edited_genre = st.selectbox("Genre", genres, index=genres.index(genre) if genre in genres else 0, key="edited_genre", label_visibility="collapsed")
            
            st.markdown("**Emotion:**")
            emotion_options = ["Happy", "Curious", "Scared", "Angry", "Surprised"]
            edited_emotion = st.selectbox("Emotion", emotion_options, index=emotion_options.index(emotion) if emotion in emotion_options else 0, key="edited_emotion", label_visibility="collapsed")
        
        # Centered Generate Story button with proper styling
        st.markdown('<div style="display: flex; justify-content: center; align-items: center; margin-top: 2rem;">', unsafe_allow_html=True)
        if st.button("Generate Story", key="generate_story", use_container_width=False):
            if not edited_idea or not edited_genre:
                st.error("Please provide both a story idea and a genre.")
                return

            session_uuid = st.session_state.get('myuuid')
            if not session_uuid:
                st.error("Session ID is missing. Please refresh and try again.")
                return

            # Use st.status for a dynamic progress indicator
            with st.status("Kicking off the story engine...", expanded=True) as status:
                # NOTE: This requires modifying `run_stepwise_story_pipeline`
                # to accept a callback function that updates the status.
                def status_callback(message):
                    status.update(label=message)

                # Store inputs in session state
                st.session_state.update({
                    'uuid': session_uuid,
                    'pending_story_idea': edited_idea,
                    'pending_genre': edited_genre,
                    'pending_age': edited_age,
                    'pending_emotion': edited_emotion,
                    'pending_name': edited_name,
                })

                story_ctx = StoryContext(
                    uuid=session_uuid,
                    idea=edited_idea,
                    genre=edited_genre,
                    tone=edited_emotion,
                    audience=edited_age,
                    **STORY_GENERATION_DEFAULTS
                )

                try:
                    # Pass the callback to the pipeline
                    # Example steps the pipeline might report:
                    # status_callback("Step 1/5: Generating story outline...")
                    # status_callback("Step 2/5: Creating character personas...")
                    # status_callback("Step 3/5: Writing the first draft...")
                    # status_callback("Step 4/5: Illustrating scenes...")
                    # status_callback("Step 5/5: Finalizing your story...")
                    result: StoryResult = asyncio.run(run_stepwise_story_pipeline(story_ctx))

                    if result and not result.error:
                        status.update(label="Story generation complete!", state="complete", expanded=False)
                        st.session_state['story_generation_started'] = True
                        st.session_state.page_idx = 4
                        st.rerun()
                    elif result and result.error:
                        status.update(label="Generation failed.", state="error")
                        st.error(f"Story generation failed: {result.error}")
                    else:
                        status.update(label="Generation failed.", state="error")
                        st.error("Story generation failed with an unknown error.")

                except Exception as e:
                    status.update(label="An unexpected error occurred.", state="error")
                    st.error(f"An error occurred during story generation: {e}")

        st.markdown('</div>', unsafe_allow_html=True)
    central_box(content) 