import streamlit as st
from core.session_manager import initialize_session_state ## managing the temp states

# Page config
st.set_page_config(
    page_title="ILLUMULUS 2025 - Storytelling Studio",
    layout="wide",    ## centered, wide
    initial_sidebar_state="auto",  ### auto, collapsed, expanded
    page_icon="assets/images/lego_welcome.png"
    
)

# Client loaders
from core.ai_clients import get_llm, get_image_client, get_tts # No changes needed in this file
from components.sidebar import sidebar
from components.header import header
from components.welcome_tab import render_welcome
from components.builder_tab import render_builder
from components.scene_tab import render_scene
from components.feedback_tab import render_feedback
from components.settings_tab import render_settings
from components.style_utils import load_global_styles
from core.theme_manager import apply_theme, get_current_theme_name


# Tabs
TABS = ["Welcome", "Builder", "Scene", "Feedback", "Settings"]

def main():
    initialize_session_state()  # 👈 Required to set default session keys
    # Initialize session state keys if they don't exist
    if "current_tab" not in st.session_state:
        st.session_state.current_tab = TABS[0]  # Default to the first tab
    if "builder_elements" not in st.session_state: # Ensure builder elements are initialized
        st.session_state.builder_elements = {}
    
    # Apply the currently selected theme to ensure colors are set in session_state
    apply_theme(get_current_theme_name())

    # Load and inject all custom CSS styles globally
    load_global_styles()

    # Render the sidebar, which now includes the navigation
    # The sidebar function (from components/sidebar.py) should contain
    # a widget like st.sidebar.radio that updates st.session_state.current_tab
    sidebar(TABS) # Pass the tabs and their icons to the sidebar
    header()

    llm_client = get_llm()
    image_client = get_image_client()
    tts_client = get_tts()

    # Map tab names to their rendering functions
    tab_functions = {
        "Welcome": render_welcome,
        "Builder": lambda: render_builder(llm_client, tts_client),
        "Scene": lambda: render_scene(llm_client, image_client, tts_client), # llm_client is now passed to render_scene
        "Feedback": render_feedback,
        "Settings": render_settings,
    }

    # Get the function for the current tab and execute it
    render_function = tab_functions.get(st.session_state.current_tab)
    if render_function:
        render_function()

if __name__ == "__main__":
    main()
