import streamlit as st
import uuid
import database
from streamlit_option_menu import option_menu
from .style_utils import get_lego_separator_html, get_option_menu_styles

def sidebar(tabs_list):
    """
    Renders the main sidebar, including navigation and session management.
    """
    with st.sidebar:
        st.title("ILLUMULUS Studio")
        st.markdown("Your creative co-pilot for digital storytelling.")

        st.markdown(get_lego_separator_html(), unsafe_allow_html=True)

        # --- Session Management ---

        if st.button("🧱 Start Building"):
            # Generate a new unique session ID
            session_id = str(uuid.uuid4())
            st.session_state.session_id = session_id

            # Persist the new session in the database
            database.create_session_in_db(session_id)

            # Reset story-related state for a fresh start
            st.session_state.builder_elements = {} # Reset builder elements
            st.session_state.story_scenes = []     # Reset generated scenes
            st.session_state.story = ""
            st.session_state.suggested_text_prompt = "" # Reset suggested text prompt
            st.session_state.suggested_image_prompt = "" # Reset suggested prompt
            st.session_state.comic_layouts = [] # Reset comic layouts
            st.session_state.captured_photo = None # Reset captured photo
            st.session_state.user_age = None       # Reset user age
            st.session_state.user_sex = None       # Reset user sex
            

            # Navigate to the welcome tab to show the success message
            st.session_state.current_tab = "Welcome"
            st.experimental_rerun()

        if st.session_state.get("session_id"):
            # Place session info in a less prominent expander
            with st.expander("Session Info"):
                st.success(f"Active Session:\n`{st.session_state.session_id[:8]}...`")
        else:
            st.info("Click 'Start Building' to kick off your story adventure.")

        st.markdown(get_lego_separator_html(), unsafe_allow_html=True)

        # --- Quick Actions (only show if a session is active) ---
        if st.session_state.get("session_id"):
            st.subheader("Quick Actions")
            if st.button("🗑️ Clear Story", key="clear_story_button", help="Reset all story elements but keep the current session.", use_container_width=True):
                # Reset only the story-related parts of the session state
                st.session_state.builder_elements = {}
                st.session_state.story_scenes = []
                st.session_state.story = ""
                st.session_state.suggested_text_prompt = ""
                st.session_state.suggested_image_prompt = ""
                st.session_state.comic_layouts = []
                st.session_state.current_tab = "Builder" # Go to builder after clearing
                st.experimental_rerun()
            st.markdown('<div style="margin-top: 20px;"></div>', unsafe_allow_html=True) # Spacer

        # --- Navigation ---
        # Using streamlit-option-menu for enhanced navigation
        # Define default icons for the tabs
        tab_icons = {
            "Welcome": "house-door-fill",
            "Builder": "tools",
            "Scene": "palette-fill",
            "Feedback": "chat-quote-fill",
            "Settings": "gear-fill",
        }

        selected_tab = option_menu(
            menu_title=None,  # Required, but we'll hide it for a cleaner look
            options=tabs_list,
            icons=[tab_icons.get(tab, "app") for tab in tabs_list],
            default_index=tabs_list.index(st.session_state.current_tab) if st.session_state.current_tab in tabs_list else 0,
            orientation="vertical",
            key="option_menu_current_tab", # Unique key for the option menu widget
            styles=get_option_menu_styles()
        )
        # Update session state with the selected tab from the option menu
        if selected_tab:
            st.session_state.current_tab = selected_tab

        # --- Sidebar Footer ---
        st.markdown(
            '<div class="lego-footer">🧰 ILLUMULUS v1.0</div>',
            unsafe_allow_html=True
        )
