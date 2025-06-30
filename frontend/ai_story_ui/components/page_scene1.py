import streamlit as st
from .layout import central_box
import os
import json
import asyncio
import sys

# Add only_agents to sys.path for import
AGENTS_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../only_agents'))
if AGENTS_PATH not in sys.path:
    sys.path.insert(0, AGENTS_PATH)

from modules.pipeline.streamlit_pipeline_reflexion import run_stepwise_story_pipeline

def render_page():
    def content():
        st.markdown("<div style='font-size: 3rem; text-align: center;'>🖼️</div>", unsafe_allow_html=True)
        st.image("https://cdn-icons-png.flaticon.com/512/182/182292.png", width=64)
        st.markdown("<div class='illumulus-field-heading'>Scene 1</div>", unsafe_allow_html=True)

        # Check if story generation was started
        if st.session_state.get('story_generation_started', False):
            # Get the pending story inputs
            idea = st.session_state.get('pending_story_idea', '')
            genre = st.session_state.get('pending_genre', '')
            
            if idea and genre:
                # Start story generation in background
                with st.spinner('Generating your story in the background...'):
                    try:
                        result = asyncio.run(run_stepwise_story_pipeline(
                            idea, genre, '', '', None, None, '', 1024, 0.7, 1.0, 0.0, 0.0
                        ))
                        (
                            background, personas, outline, draft, improved, story_file, timing_report, errors
                        ) = result
                        st.session_state['story_background'] = background
                        st.session_state['story_personas'] = personas
                        st.session_state['story_outline'] = outline
                        st.session_state['story_draft'] = draft
                        st.session_state['story_final'] = improved
                        st.session_state['story_file'] = story_file
                        st.session_state['story_timing'] = timing_report
                        st.session_state['story_errors'] = errors
                        st.session_state['story_generation_complete'] = True
                        st.session_state['story_generation_started'] = False
                        st.success("Story generated successfully!")
                    except Exception as e:
                        st.error(f"Error generating story: {str(e)}")
                        st.session_state['story_generation_started'] = False

        # Load the first paragraph from final_story.json, skipping <story> tag
        story_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../only_agents/final_story.json'))
        first_paragraph = "[Story not found]"
        if os.path.exists(story_path):
            with open(story_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                story = data.get('story', '')
                # Remove <story> tag if present
                story = story.lstrip('<story>').lstrip().replace('\r', '')
                paragraphs = [p.strip() for p in story.split('\n\n') if p.strip()]
                # Remove any paragraph that is just <story> or empty
                paragraphs = [p for p in paragraphs if p.lower() != '<story>' and p]
                if paragraphs:
                    first_paragraph = paragraphs[0]

        # Find the latest story image (story_image/story_*_webis_image_1.png)
        image_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../only_agents/story_image'))
        image_path = None
        if os.path.isdir(image_dir):
            images = [f for f in os.listdir(image_dir) if f.endswith('_webis_image_1.png')]
            if images:
                # Use the image with the highest story number
                images.sort(reverse=True)
                image_path = os.path.join(image_dir, images[0])
        if image_path and os.path.exists(image_path):
            st.image(image_path, width=320)
        else:
            st.image("https://placehold.co/320x180?text=Scene+1+Image", width=320)

        st.markdown(f"**Scene 1 Narrative:**\n{first_paragraph}")
        st.button("Play Narration", key="play_scene1")
        
        # Centered Next button
        st.markdown('<div style="display: flex; justify-content: center; align-items: center; margin-top: 2rem;">', unsafe_allow_html=True)
        if st.button("Next ➡️", key="scene1_next", use_container_width=False):
            st.session_state.page_idx = 5  # Scene 2 page
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    central_box(content)