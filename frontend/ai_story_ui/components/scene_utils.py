import streamlit as st
import logging
from only_agents.modules.utils.scene_loader import SceneManager
import os
# Configure logging to print to stdout
logging.basicConfig(level=logging.DEBUG, format="%(asctime)s %(levelname)s %(message)s")


@st.cache_resource
def get_scene_manager(uuid: str):
    # This must match the PROJECT_ROOT + only_agents folder you used when saving
    PROJECT_ROOT = os.path.abspath(
        os.path.join(os.path.dirname(__file__), os.pardir, os.pardir)
    )
    story_path = os.path.join('/home/prims/Projects/project-illumulus-ss25/demo2/only_agents/only_agents',
        f"final_story_{uuid}.json"
    )
    st.write(f"🔍 loading story from: {story_path}")  # optional debug
    return SceneManager(story_path)

def create_scene_page(scene_num: int, custom_nav: bool = False):
    def render_page():
        session_uuid = st.session_state.get("myuuid")
        if not session_uuid:
            st.error("Could not find a story session. Please go back and generate a story first.")
            return

        scene_manager = get_scene_manager(session_uuid)

        st.markdown(f"### Scene {scene_num}")
        placeholder = st.empty()               # ← single slot to update

        # Stream word-by-word
        for chunk in scene_manager.artificial_streaming_by_word(scene_num, rate=0.1):
            placeholder.markdown(chunk)        # ← overwrites previous
        # endfor

        if custom_nav:
            col = st.columns([1,2,1])
            with col[1]:
                if st.button("Next Scene ➡️", key=f"scene{scene_num}_next"):
                    st.session_state.page_idx += 1
                    st.rerun()

    return render_page

