import streamlit as st
from .style_utils import get_lego_separator_html
import random
from .inspiration_gallery import render_inspiration_gallery
from utils.constants import (
    SAMPLE_NAMES,
    SAMPLE_ROLES,
    SAMPLE_TRAITS_SETS,
    SAMPLE_SETTINGS,
    SAMPLE_OPENING_IDEAS,
    SAMPLE_GENRES,
    SAMPLE_TONES,
)

def suggest_characters():
    name = random.choice(SAMPLE_NAMES)
    role = random.choice(SAMPLE_ROLES)
    traits = random.choice(SAMPLE_TRAITS_SETS)
    st.session_state.builder_elements["characters"] = f"{name}, {role}. Traits: {traits}."

def suggest_setting():
    st.session_state.builder_elements["setting"] = random.choice(SAMPLE_SETTINGS)

def suggest_plot():
    st.session_state.builder_elements["plot"] = random.choice(SAMPLE_OPENING_IDEAS)


def render_builder(llm_client, tts_client):
    """ # No changes needed in this file
    Renders the Builder tab for defining story elements.
    """
    st.title("🧱 Builder's Workshop")
    st.markdown("Define the key elements of your story, one brick at a time.")

    if "builder_elements" not in st.session_state:
        st.session_state.builder_elements = {}

    # --- User Attributes (Camera) ---
    with st.expander("📸 Your Storyteller Profile", expanded=True):
        st.markdown("Let's capture a bit about you to tailor the experience! (This is a dummy feature for now.)")
        
        # Camera input
        captured_photo = st.camera_input("Take a photo", key="user_photo_capture")

        if captured_photo is not None:
            st.session_state.captured_photo = captured_photo.getvalue() # Store photo bytes
            st.image(captured_photo, caption="Your Photo", use_column_width=False, width=200)

            # Dummy attribute extraction (replace with actual ML model in a real app)
            if st.session_state.user_age is None: # Only run dummy detection once per photo
                with st.spinner("Analyzing your photo... (dummy detection)"):
                    # Simulate some processing time
                    import time
                    time.sleep(1) 
                    
                    # Dummy values
                    dummy_age = random.randint(18, 65)
                    dummy_sex = random.choice(["Male", "Female", "Non-binary"])
                    dummy_expression = random.choice(["Happy", "Neutral", "Surprised", "Thoughtful"])
                    
                    st.session_state.user_age = dummy_age
                    st.session_state.user_sex = dummy_sex
                    st.session_state.user_expression = dummy_expression
                    st.success("Analysis complete!")

            # Display detected attributes and ask for confirmation
            st.subheader("Detected Attributes:")
            col_attr1, col_attr2, col_attr3 = st.columns(3)
            with col_attr1:
                st.metric("Age", st.session_state.user_age)
            with col_attr2:
                st.metric("Sex", st.session_state.user_sex)
            with col_attr3:
                st.metric("Expression", st.session_state.user_expression)

            st.markdown("---")
            st.markdown("Are these attributes correct? You can adjust them below if needed.")

            # Allow user to adjust/confirm
            st.session_state.user_age = st.number_input("Confirm/Adjust Age", min_value=1, max_value=120, value=st.session_state.user_age, key="confirm_age")
            st.session_state.user_sex = st.selectbox("Confirm/Adjust Sex", ["Male", "Female", "Non-binary", "Prefer not to say"], index=["Male", "Female", "Non-binary", "Prefer not to say"].index(st.session_state.user_sex) if st.session_state.user_sex else 0, key="confirm_sex")
            st.session_state.user_expression = st.selectbox("Confirm/Adjust Expression", ["Happy", "Neutral", "Surprised", "Thoughtful", "Other"], index=["Happy", "Neutral", "Surprised", "Thoughtful", "Other"].index(st.session_state.user_expression) if st.session_state.user_expression else 0, key="confirm_expression")

            if st.button("Confirm Attributes", key="confirm_attributes_button"):
                st.success("Attributes confirmed! You can now proceed with building your story.")
                # In a real app, you might use these attributes to influence story generation
                # For now, just confirmation is enough.
        elif st.session_state.captured_photo is not None:
            # If photo was taken in a previous run but camera input is now empty (e.g., user cleared it)
            st.info("Photo cleared. Take a new one to update your profile.")
            st.session_state.captured_photo = None
            st.session_state.user_age = None
            st.session_state.user_sex = None
            st.session_state.user_expression = None

    # --- Characters ---
    with st.expander("👤 Characters", expanded=True):
        cols = st.columns([3, 1])
        with cols[0]:
            st.markdown("Describe the main characters in your story. Consider their personalities, backstories, and relationships.")
        with cols[1]:
            st.button("💡 Inspire Me", on_click=suggest_characters, key="suggest_chars", use_container_width=True, help="Generate a random character concept.")

        character_description = st.text_area(
            "Character Details:",
            value=st.session_state.builder_elements.get("characters", ""),
            height=150,
            placeholder="e.g., A brave knight, a mischievous dragon, and a wise old wizard...",
            help="Provide detailed descriptions of each character."
        )
        st.session_state.builder_elements["characters"] = character_description

    # --- Setting ---
    with st.expander("🏞️ Setting", expanded=False):
        cols = st.columns([3, 1])
        with cols[0]:
            st.markdown("Describe the environment where your story takes place. Consider the time period, location, and atmosphere.")
        with cols[1]:
            st.button("💡 Inspire Me", on_click=suggest_setting, key="suggest_setting", use_container_width=True, help="Generate a random setting concept.")

        setting_description = st.text_area(
            "Setting Details:",
            value=st.session_state.builder_elements.get("setting", ""),
            height=150,
            placeholder="e.g., A medieval castle, a futuristic city, or a mystical forest...",
            help="Describe the key locations and overall environment of your story."
        )
        st.session_state.builder_elements["setting"] = setting_description

    # --- Plot ---
    with st.expander("📜 Plot", expanded=False):
        cols = st.columns([3, 1])
        with cols[0]:
            st.markdown("Outline the main events and conflicts in your story. What is the central problem, and how do the characters overcome it?")
        with cols[1]:
            st.button("💡 Inspire Me", on_click=suggest_plot, key="suggest_plot", use_container_width=True, help="Generate a random plot idea.")

        plot_description = st.text_area(
            "Plot Outline:",
            value=st.session_state.builder_elements.get("plot", ""),
            height=200,
            placeholder="e.g., The knight must rescue the princess from the dragon's tower...",
            help="Provide a summary of the main events and conflicts in your story."
        )
        st.session_state.builder_elements["plot"] = plot_description

    # --- Style ---
    with st.expander("✍️ Style", expanded=False):
        cols = st.columns([3, 1])
        with cols[0]:
            st.markdown("Define the tone and style of your story. Is it humorous, serious, adventurous, or something else?")
        with cols[1]:
            st.button("💡 Inspire Me", on_click=lambda: st.session_state.update(builder_elements={**st.session_state.builder_elements, 'style': f"A {random.choice(SAMPLE_TONES).lower()} {random.choice(SAMPLE_GENRES).lower()} story."}), key="suggest_style", use_container_width=True, help="Generate a random style concept.")

        style_description = st.text_input(
            "Writing Style:",
            value=st.session_state.builder_elements.get("style", ""),
            placeholder="e.g., Whimsical, epic fantasy, mystery...",
            help="Describe the desired writing style and tone for your story."
        )
        st.session_state.builder_elements["style"] = style_description

    # --- Story Generation ---
    st.markdown(get_lego_separator_html(), unsafe_allow_html=True)
    st.write("With these elements defined, you're ready to start building your story scene by scene!")
    st.info("Tip: Go to the **🎨 Scene** tab to start generating content for your story.")

    render_inspiration_gallery()