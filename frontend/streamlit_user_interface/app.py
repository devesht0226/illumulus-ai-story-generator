import streamlit as st
import uuid # For generating unique session IDs
import random # For "Surprise Me!" feature

# Core AI clients
from llm_client import LLMClient
from image_client import WebisImageClient, WebisAPI # Ensure WebisAPI is imported
from tts_client import CoquiTTSClient

# Utility modules
import config
import database
from story_utils import generate_heroic_arc_seed

# Page configuration
st.set_page_config(
    page_title="ILLUMULS 2025 - Storytelling Studio",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Constants
tabs = ["Welcome", "Builder", "Scene", "Narrator", "Feedback", "Settings"]

# Sample data for "Surprise Me!" feature
SAMPLE_NAMES = ["Lyra", "Jax", "Corbin", "Elara", "Rhys", "Seraphina", "Kael", "Orion", "Mira"]
SAMPLE_ROLES = [
    "a lone wanderer", "a disgraced knight", "a curious scholar",
    "a rebel leader", "a forgotten artisan", "a master thief",
    "an apprentice mage", "a seasoned detective", "a reluctant prophet"
]
SAMPLE_TRAITS_SETS = [
    "brave, resourceful, haunted by a past mistake",
    "cynical, witty, surprisingly loyal to close friends",
    "optimistic, naive, possesses an unexpected hidden talent",
    "stoic, determined, seeking redemption for their family",
    "mischievous, agile, a trickster with a heart of gold",
    "analytical, observant, struggles with social cues",
    "charismatic, persuasive, but harbors a dark secret"
]
SAMPLE_OPENING_IDEAS = [
    "A mysterious artifact was unearthed in the old ruins, humming with an unknown energy...",
    "The prophecy spoke of a hero who would rise when the twin moons cast a crimson shadow...",
    "In a city powered by forgotten steam-tech, a dangerous secret was about to be revealed...",
    "They said the Whispering Woods was cursed, but I had to find the source of the whispers...",
    "A coded message arrived on a datapad, promising a treasure beyond imagination, or a deadly trap...",
    "The grand library, repository of all known and forgotten lore, had one book that was never meant to be opened...",
    "A sudden solar flare knocked out all technology, plunging the colony back into a primitive age..."
]

# New Sample Data for Builder
SAMPLE_GENRES = ["Fantasy", "Sci-Fi", "Mystery", "Romance", "Horror", "Adventure", "Historical Fiction", "Thriller", "Contemporary Drama"]
SAMPLE_TONES = ["Serious", "Comedic", "Dark & Gritty", "Lighthearted & Whimsical", "Epic & Grandiose", "Suspenseful & Tense", "Satirical & Ironic", "Hopeful & Optimistic"]
SAMPLE_AUDIENCES = ["Adults (18+)", "Young Adults (13-17)", "Children (8-12)", "General Audience (All Ages)"]
SAMPLE_SETTINGS = [
    "a bustling futuristic city with flying vehicles and towering skyscrapers.",
    "a forgotten medieval kingdom shrouded in mist and ancient magic.",
    "a quiet suburban town where nothing is as it seems.",
    "a derelict spaceship drifting through the uncharted regions of the cosmos.",
    "an enchanted forest filled with mythical creatures and hidden dangers."
]
SAMPLE_CONFLICTS = [
    "must uncover a conspiracy that threatens their entire community.",
    "is searching for a lost artifact of immense power before it falls into the wrong hands.",
    "needs to escape a dangerous pursuer while protecting a valuable secret.",
    "is struggling to come to terms with a newfound ability and its consequences.",
    "must make a difficult choice between personal desire and the greater good."
]
# Initialize settings and database
config.init_settings()
database.init_db()

# Cached clients
@st.cache_resource
def get_llm():
    return LLMClient(
        endpoint=config.get_setting("llm_endpoint"),
        model=config.get_setting("llm_model"),
    )

@st.cache_resource
def get_image_client():
    return WebisImageClient()

@st.cache_resource
def get_tts():
    return CoquiTTSClient(
        model_name=config.get_setting("tts_model_name")
    )

# Sidebar layout
def sidebar():
    st.sidebar.title("ILLUMULS 2025")
    st.sidebar.markdown("---")
    # Session
    if st.sidebar.button("New Session"):
        session_id = str(uuid.uuid4())
        database.create_session_in_db(session_id)
        st.session_state.session_id = session_id
        # Initialize/clear story elements for the new session
        st.session_state.story_elements = []
        st.session_state.story = "" # Maintained as concatenated text

        # st.session_state.story_builder_intro_played = False # If you re-add intro logic
    sid = st.session_state.get("session_id")
    if sid:
        st.sidebar.success(f"Session: {sid[:8]}...")
    else:
        st.sidebar.warning("No session. Create one.")

    # Ensure story_elements and story exist in session_state
    if "story_elements" not in st.session_state:
        st.session_state.story_elements = []
    if "story" not in st.session_state: # For sessions loaded without explicit new session click
        st.session_state.story = ""
# Header with metrics
def header():
    cols = st.columns([3,1]) # Adjusted columns for one less metric
    with cols[0]:
        st.title(" ILLUMULS Storytelling Studio")
    with cols[1]:
        st.metric("Stories Created", database.count_stories())
    st.markdown("---")

# Welcome tab / Front Page
def render_welcome():
    # You can replace this with your actual logo URL or path if you have one
    # st.image("path_to_your_logo.png", width=200) 
    st.title(" Welcome to the ILLUMULS Storytelling Studio! ")
    st.subheader("Your AI-Powered Partner for Crafting Immersive Narratives")

    st.markdown("""
    Unleash your creativity and embark on a journey of digital storytelling. With ILLUMULS, you can:

    *   💡 **Spark Ideas:** Generate unique story seeds with the **Builder**.
    *   🎨 **Visualize Worlds:** Create stunning illustrations for your scenes in the **Scene Creator**.
    *   🗣️ **Hear Your Story:** Bring characters and narratives to life with AI narration in the **Narrator** tab.
    *   🔄 **Evolve Plots:** Provide feedback and guide the story's direction.

    Ready to begin your adventure?
    """)

    if not st.session_state.get("session_id"):
        st.info("👇 **First, click 'New Session' in the sidebar to get started!**")
    else:
        st.success(f"✅ You're all set with session: **{st.session_state.session_id[:8]}...**")
        st.markdown("Navigate using the dropdown menu above or jump straight into a tab.")

    st.markdown("---")
    st.markdown("### How It Works:")
    st.markdown("""
    1.  **Start a Session:** Click "New Session" in the sidebar. This creates a unique space for your story.
    2.  **Build Your Foundation:** Go to the "Builder" tab. Define your character, themes, and an opening idea. Generate your initial story seed.
    3.  **Expand Your Narrative:** In the "Scene" tab, continue the story, make choices, and generate images.
    4.  **Add Voice:** Use the "Narrator" tab to create audio for your story.
    5.  **Refine and Iterate:** Provide feedback in the "Feedback" tab.
    6.  **Customize:** Adjust AI settings in the "Settings" tab.
    """)
    st.markdown("---")

# Helper function to get concatenated text from story_elements
def get_concatenated_story_text(elements):
    text_parts = [el["content"] for el in elements if el["type"] == "text"]
    return "\n\n".join(text_parts)

# New function to render story in a blog style
def render_story_blog_style(elements):
    if not elements:
        st.info("Your story will appear here as you build it.")
        return

    for i, element in enumerate(elements):
        if element["type"] == "text":
            st.markdown(element["content"])
        elif element["type"] == "image":
            st.image(element["content"], use_column_width=True, caption=f"Illustration for scene {i//2 + 1}") # Simple caption
        
        if element.get("audio_path"):
            st.audio(element["audio_path"])
        st.markdown("---") # Separator between elements

# Builder tab
def render_builder(llm, tts):
    st.header("🛠 Story Builder")
    with st.expander("How it works 🛈", expanded=False):
        st.write("Define your character and setting, then generate an AI-crafted story seed following a classic heroic arc.")
    if "story_elements" not in st.session_state: # Ensure initialization
        st.session_state.story_elements = []

    # Initialize session state keys for builder inputs if they don't exist
    # This allows "Surprise Me!" to update them and widgets to reflect changes.
    if "builder_char_name" not in st.session_state:
        st.session_state.builder_char_name = "Alex"
    if "builder_char_role" not in st.session_state:
        st.session_state.builder_char_role = "Explorer"
    if "builder_char_traits" not in st.session_state:
        st.session_state.builder_char_traits = "brave, curious"
    if "builder_story_themes" not in st.session_state:
        st.session_state.builder_story_themes = config.get_setting("default_themes", ["Time Travel"])
    if "builder_story_genre" not in st.session_state:
        st.session_state.builder_story_genre = SAMPLE_GENRES[0] # Default to first genre
    if "builder_story_tone" not in st.session_state:
        st.session_state.builder_story_tone = SAMPLE_TONES[0] # Default to first tone
    if "builder_target_audience" not in st.session_state:
        st.session_state.builder_target_audience = SAMPLE_AUDIENCES[0] # Default to first audience
    if "builder_setting_snippet" not in st.session_state:
        st.session_state.builder_setting_snippet = "A world on the brink of change..."
    if "builder_central_conflict" not in st.session_state: # This will be part of opening prompt for now
        st.session_state.builder_central_conflict = "faces an unexpected challenge."
    if "builder_opening_prompt" not in st.session_state:
        st.session_state.builder_opening_prompt = config.get_setting("default_prompt", "A new adventure begins...")

    cols = st.columns(2)
    with cols[0]:
        st.subheader("🎭 Character Core")
        st.text_input("Character Name", value=st.session_state.builder_char_name, key="builder_char_name")
        st.text_input("Role", value=st.session_state.builder_char_role, key="builder_char_role")
        st.text_area("Traits (comma-separated)", value=st.session_state.builder_char_traits, key="builder_char_traits")

        st.markdown("---")
        st.subheader("📸 Visual Inspiration (Optional)")
        # Camera input for character visual
        char_inspiration_img = st.camera_input("Take a picture for your character!", key="builder_camera_inspiration")

        if char_inspiration_img:
            st.image(char_inspiration_img, caption="Character Visual Inspiration", width=200)

        st.markdown("---")
        st.subheader("📜 Story Foundation")
        st.selectbox("Genre", SAMPLE_GENRES, index=SAMPLE_GENRES.index(st.session_state.builder_story_genre), key="builder_story_genre")
        st.selectbox("Tone", SAMPLE_TONES, index=SAMPLE_TONES.index(st.session_state.builder_story_tone), key="builder_story_tone")
        st.selectbox("Target Audience", SAMPLE_AUDIENCES, index=SAMPLE_AUDIENCES.index(st.session_state.builder_target_audience), key="builder_target_audience")

        available_themes = config.get_setting("available_themes", ["Time Travel", "Magic", "Sci-Fi"])
        st.multiselect( # Variable 'themes' not needed as it's directly tied to session state
            "Themes",
            options=available_themes,
            default=st.session_state.builder_story_themes, # Set default explicitly from session state
            key="builder_story_themes"
        )
        st.text_area("Primary Setting Snippet", value=st.session_state.builder_setting_snippet, key="builder_setting_snippet", placeholder="e.g., A neon-lit cyberpunk city in perpetual rain.")
        st.text_area("Central Conflict or Goal Idea", value=st.session_state.builder_central_conflict, key="builder_central_conflict", placeholder="e.g., To find a cure for a mysterious plague.")
        
        st.text_area("Your Custom Opening Scene / First Line", value=st.session_state.builder_opening_prompt, key="builder_opening_prompt", placeholder="e.g., The old clock tower chimed thirteen...")

        # "Surprise Me!" Button
        if st.button("🎲 Surprise Me!"):
            st.session_state.builder_char_name = random.choice(SAMPLE_NAMES)
            st.session_state.builder_char_role = random.choice(SAMPLE_ROLES)
            st.session_state.builder_char_traits = random.choice(SAMPLE_TRAITS_SETS)
            # Ensure at least one theme, max two for variety
            num_themes_to_pick = random.randint(1, min(2, len(available_themes)))
            st.session_state.builder_story_themes = random.sample(available_themes, num_themes_to_pick)
            st.session_state.builder_story_genre = random.choice(SAMPLE_GENRES)
            st.session_state.builder_story_tone = random.choice(SAMPLE_TONES)
            st.session_state.builder_target_audience = random.choice(SAMPLE_AUDIENCES)
            st.session_state.builder_setting_snippet = random.choice(SAMPLE_SETTINGS)
            st.session_state.builder_opening_prompt = random.choice(SAMPLE_OPENING_IDEAS)
            st.session_state.builder_central_conflict = random.choice(SAMPLE_CONFLICTS)
            st.rerun() # Rerun to update input fields with new values

        if st.button("Generate Seed"):
            with st.spinner("Crafting your heroic opening... 📜✨"):
                placeholder = st.empty()
                generated_seed_text = ""
                # Use values from session_state keys

                # Combine user's opening prompt with the central conflict for a richer start
                combined_opening_idea = f"{st.session_state.builder_opening_prompt}\nCharacter's central conflict/goal: {st.session_state.builder_char_name} {st.session_state.builder_central_conflict}"

                for chunk in generate_heroic_arc_seed(
                    llm,
                    st.session_state.builder_char_name,
                    st.session_state.builder_char_role,
                    st.session_state.builder_char_traits,
                    st.session_state.builder_story_themes,
                    st.session_state.builder_story_genre,
                    st.session_state.builder_story_tone,
                    st.session_state.builder_target_audience,
                    st.session_state.builder_setting_snippet,
                    combined_opening_idea, # Pass the combined idea
                    temperature=config.get_setting("llm_temperature"),
                    max_tokens=config.get_setting("llm_max_tokens"),
                ):
                    generated_seed_text += chunk
                    placeholder.markdown(generated_seed_text + "...") # Indicate streaming

                # Update story_elements and the concatenated story string
                st.session_state.story_elements = [{"type": "text", "content": generated_seed_text}]
                st.session_state.story = generated_seed_text # Keep the single string story in sync
                placeholder.empty() # Clear the streaming placeholder
                st.success("🎉 Story seed generated! Check the preview. 👉")
            st.rerun() # Rerun to render the story using render_story_blog_style and update narration options

    with cols[1]:
        st.subheader("Story Preview")
        render_story_blog_style(st.session_state.get("story_elements", []))

        # Narrate Seed Section (replaces "Play Intro Speaker" and old "Narrate Seed")
        if st.session_state.get("story_elements") and st.session_state.story_elements[0]["type"] == "text":
            seed_element = st.session_state.story_elements[0]
            seed_text_content = seed_element["content"]

            builder_speakers = []
            try:
                builder_speakers = tts.list_speakers()
            except Exception as e:
                st.warning(f"Could not retrieve speaker list for seed narration: {e}")

            selected_builder_speaker = None
            if builder_speakers:
                selected_builder_speaker = st.selectbox(
                    "Narrator Voice for Seed",
                    builder_speakers,
                    index=0, # Default to first speaker
                    key="builder_seed_speaker_select"
                )
            elif hasattr(tts, 'tts') and tts.tts.is_multi_speaker: # Check if model expects speakers
                 st.error("This TTS model requires a speaker, but none were found. Cannot narrate seed.")

            can_narrate_seed = bool(seed_text_content and not seed_element.get("audio_path"))
            if hasattr(tts, 'tts') and tts.tts.is_multi_speaker and not selected_builder_speaker:
                can_narrate_seed = False

            if st.button("🎤 Narrate Seed", disabled=not can_narrate_seed, key="narrate_seed_button"):
                if hasattr(tts, 'tts') and tts.tts.is_multi_speaker and not selected_builder_speaker:
                    st.error("A speaker must be selected for this TTS model to narrate the seed.")
                else:
                    session_id = st.session_state.get("session_id", "anon")
                    tts_path = f"seed_narration_{session_id}.wav"
                    try:
                        with st.spinner(f"Narrating seed with '{selected_builder_speaker if selected_builder_speaker else 'default voice'}'..."):
                            tts.synthesize_to_file(
                                text=seed_text_content,
                                speaker=selected_builder_speaker, # Pass selected speaker
                                language="en", file_path=tts_path
                            )
                        st.session_state.story_elements[0]["audio_path"] = tts_path
                        st.rerun() # Update display with audio player & disable button
                    except Exception as e:
                        st.error(f"Error narrating seed: {e}")
        else:
            st.info("Your story seed will appear here once generated.")

# Scene tab
def render_scene(llm, img, tts): # Add tts client here
    st.header("🎨 Scene Creator")
    if "story_elements" not in st.session_state: # Ensure initialization
        st.session_state.story_elements = []

    if not st.session_state.story_elements:
        st.info("Generate a seed first in 'Builder'.")
        return

    st.subheader("Your Story So Far")
    render_story_blog_style(st.session_state.story_elements)
    
    st.markdown("---")
    st.subheader("Continue Your Narrative")
    
    # Speaker selection for scene narration
    scene_speakers = []
    try:
        scene_speakers = tts.list_speakers()
    except Exception as e:
        st.error(f"Could not retrieve speaker list for scene narration: {e}")

    selected_scene_speaker = None
    if scene_speakers:
        selected_scene_speaker = st.selectbox("Narrator Voice for Scene", scene_speakers, index=0, key="scene_speaker_select")

    continuation_prompt = st.text_area("What happens next? Or describe the scene for an illustration:", height=100)


    cols = st.columns([2,1])
    with cols[0]:
        if st.button("✍️ Add to Story"):
            if not continuation_prompt:
                st.warning("Please write what happens next.")
            else:
                # Use the current concatenated story as context for the LLM
                current_full_story = get_concatenated_story_text(st.session_state.story_elements)
                
                # Placeholder for the new text block being streamed
                new_text_placeholder = st.empty()
                streamed_continuation = ""
                
                msgs = [{"role":"assistant", "content": current_full_story},
                        {"role":"user", "content": continuation_prompt}]
                
                for chunk in llm.stream_chat(
                    msgs,
                    temperature=float(config.get_setting("llm_temperature")), # Ensure float
                    max_tokens=config.get_setting("llm_max_tokens"),
                ):
                    streamed_continuation += chunk
                    new_text_placeholder.markdown(streamed_continuation)
                
                # Add the completed new text block to story_elements
                st.session_state.story_elements.append({"type": "text", "content": streamed_continuation})
                # Update the main story string
                st.session_state.story = get_concatenated_story_text(st.session_state.story_elements)
                new_text_placeholder.empty() # Clear the streaming placeholder
                st.rerun() # Rerun to display the new structure

    # Button to narrate the last added text scene
    if st.session_state.story_elements and st.session_state.story_elements[-1]["type"] == "text" and not st.session_state.story_elements[-1].get("audio_path"):
        if st.button("🎤 Narrate Last Scene", key="narrate_last_scene_button"):
            if not selected_scene_speaker:
                st.error("Please select a narrator voice above.")
            else:
                last_scene_text = st.session_state.story_elements[-1]["content"]
                session_id = st.session_state.get("session_id", "anon")
                scene_index = len([el for el in st.session_state.story_elements if el["type"] == "text"]) -1
                tts_path = f"scene_{scene_index}_narration_{session_id}.wav"
                try:
                    with st.spinner(f"Narrating scene with {selected_scene_speaker}..."):
                        tts.synthesize_to_file(text=last_scene_text, speaker=selected_scene_speaker, language="en", file_path=tts_path)
                    st.session_state.story_elements[-1]["audio_path"] = tts_path # type: ignore
                    st.rerun()
                except Exception as e:
                    st.error(f"Error narrating scene: {e}")


    with cols[1]:
        if st.button("🖼️ Generate Illustration for Last Scene"):
            prompt_for_image = continuation_prompt if continuation_prompt else st.session_state.story_elements[-1]["content"] if st.session_state.story_elements and st.session_state.story_elements[-1]["type"] == "text" else "A scene from the story."
            if prompt_for_image:
                with st.spinner("Generating illustration..."):
                    img_obj = img.generate_image(prompt_for_image) 
                    st.session_state.story_elements.append({"type": "image", "content": img_obj}) # type: ignore
                    st.rerun() # Rerun to display the new image
            else:
                st.warning("Cannot generate image without some text context (either from the story or your input above).")

# Narrator tab
def render_narrator(tts):
    st.header("🔊 Narrator")
    # `st.session_state.story` is still maintained as the full concatenated text
    current_story_text_for_tts = st.session_state.get("story", "")
    if not current_story_text_for_tts:
        st.info("Generate a story first.")
        return
    
    speakers = []
    try:
        speakers = tts.list_speakers()
    except Exception as e:
        st.error(f"Could not retrieve speaker list: {e}. Narration may not be possible.")
        # speakers list remains empty

    selected_speaker = None
    if speakers:
        selected_speaker = st.selectbox("Speaker", speakers, index=0 if speakers else None) # Default to first if available
    else:
        # This error is crucial for multi-speaker models like XTTS
        st.error("No speakers available for this TTS model. Cannot generate narration.")

    # Disable button if no speakers are available for a model that requires one
    can_generate_narration = bool(speakers)

    if st.button("Generate & Play", disabled=not can_generate_narration):
        if not selected_speaker: # Safeguard, though selectbox should provide one if speakers exist
            st.error("A speaker must be selected for narration.")
            return

        session_id = st.session_state.get("session_id", "anon")
        out_path = f"narration_{session_id}.wav"
        try:
            tts.synthesize_to_file(
                text=current_story_text_for_tts,
                speaker=selected_speaker, # Will be a valid speaker ID
                language="en",
                file_path=out_path,
            )
            st.audio(out_path)
        except Exception as e:
            st.error(f"Error during TTS synthesis for narration: {e}")

# Feedback tab
def render_feedback():
    st.header("💬 Feedback & Branching")
    session_id = st.session_state.get("session_id")
    if not session_id:
        st.warning("Start a session to enable feedback.")
        return
    
    # `st.session_state.story` is still maintained as the full concatenated text
    current_story_text = st.session_state.get("story", "")
    if current_story_text:
        st.markdown(f"**Regarding story:**\n> {current_story_text[:200]}...")
    else:
        st.info("No active story to give feedback on.")

    with st.expander("Submit feedback or branch", expanded=True):
        comment = st.text_area("Your comment:")
        # branch = st.checkbox("This is a new branch point") # Removed branching checkbox
        if st.button("Submit"):
            if not comment: # Simplified condition
                st.warning("Please provide a comment.")
                return
            
            # Call to database.save_story_feedback will be simplified (is_branch removed)
            ok = database.save_story_feedback(
                session_id=session_id,
                story_segment=current_story_text,
                comment=comment
                # is_branch=branch # Removed
            )
            if ok:
                st.success("Saved. Thank you!")
            else:
                st.error("Failed to save feedback.") # Generic error, db function should st.error

# Settings tab
def render_settings():
    st.header("⚙️ Settings")
    with st.expander("LLM Configuration"):
        endpoint = st.text_input("Endpoint", value=config.get_setting("llm_endpoint"))
        model = st.text_input("Model", value=config.get_setting("llm_model"))
        temp = st.slider("Temperature", 0.0, 2.0, float(config.get_setting("llm_temperature")))
        tokens = st.number_input("Max Tokens", 50, 8000, int(config.get_setting("llm_max_tokens")))
        if st.button("Save LLM Settings"):
            config.update_setting("llm_endpoint", endpoint)
            config.update_setting("llm_model", model)
            config.update_setting("llm_temperature", temp)
            config.update_setting("llm_max_tokens", tokens)
            st.success("LLM settings updated. May require app rerun or client reload on next use.")
            
    with st.expander("TTS Configuration"):
        # Simplified TTS model input, does not fetch list from API anymore
        tts_model = st.text_input("TTS Model", value=config.get_setting("tts_model_name"))
        if st.button("Save TTS Settings"):
            config.update_setting("tts_model_name", tts_model)
            st.success("TTS settings updated. May require app rerun or client reload on next use.")
            
    
    st.subheader("Image Generation Settings (Informational)")
    # Accessing class variables directly for display
    st.markdown(f"- **Default API URL:** `{WebisAPI.url}`")
    st.markdown(f"- **Default Fallback URL:** `{WebisAPI.fallback}`")
    st.caption("Image client API URLs are currently set within its client code.")


# Main execution
def main():
    sidebar()
    header() # New header with metrics
    llm_client = get_llm()
    image_client = get_image_client()
    tts_client = get_tts()

    # Navigation changed from st.tabs to st.selectbox
    selected_tab = st.selectbox("Navigate to", tabs)

    if selected_tab == "Welcome":
        render_welcome()
    elif selected_tab == "Builder":
        render_builder(llm_client, tts_client)
    elif selected_tab == "Scene":
        render_scene(llm_client, image_client, tts_client) # Pass tts_client here
    elif selected_tab == "Narrator":
        render_narrator(tts_client)
    elif selected_tab == "Feedback":
        render_feedback()
    elif selected_tab == "Settings":
        render_settings()

if __name__ == "__main__":
    main()