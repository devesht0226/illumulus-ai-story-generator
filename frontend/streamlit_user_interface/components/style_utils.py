import streamlit as st
import base64
from pathlib import Path

def _darken_color(hex_color: str, amount: float = 0.25) -> str:
    """Darkens a hex color by a given amount. Robust against different hex formats."""
    hex_color = hex_color.lstrip('#')
    if len(hex_color) == 3:
        hex_color = "".join([c*2 for c in hex_color])
    
    if len(hex_color) != 6:
        return "#555555" # Fallback for invalid hex

    try:
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        darker_rgb = tuple(max(0, int(c * (1 - amount))) for c in rgb)
        return f"#{darker_rgb[0]:02x}{darker_rgb[1]:02x}{darker_rgb[2]:02x}"
    except ValueError:
        return "#555555" # Fallback for invalid hex

def _hex_to_rgb(hex_color: str) -> str:
    """Converts a hex color to an RGB string (e.g., "255, 0, 0")."""
    hex_color = hex_color.lstrip('#')
    if len(hex_color) == 3:
        hex_color = "".join([c*2 for c in hex_color])
    if len(hex_color) != 6:
        return "85, 85, 85" # Fallback for invalid hex

    try:
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        return f"{rgb[0]}, {rgb[1]}, {rgb[2]}"
    except ValueError:
        return "85, 85, 85" # Fallback for invalid hex

def _get_lego_button_css(primary_color: str) -> str:
    """Generates CSS to make the primary sidebar button look like a Lego brick."""
    shadow_color = _darken_color(primary_color)
    return f"""
    @keyframes pulse-shadow {{
        0% {{ box-shadow: 0 4px 0 {shadow_color}; }}
        50% {{ box-shadow: 0 6px 0 {shadow_color}; transform: translateY(-2px); }}
        100% {{ box-shadow: 0 4px 0 {shadow_color}; }}
    }}
    /* Target the first button in the sidebar for the "Lego brick" style */
    div[data-testid="stSidebar"] .stButton:first-of-type > button {{
        background-color: {primary_color};
        color: white;
        border: 2px solid {shadow_color};
        border-radius: 5px;
        padding: 10px 0px;
        font-weight: bold;
        box-shadow: 0 4px 0 {shadow_color};
        transition: all 0.1s ease-in-out;
        width: 100%;
        animation: pulse-shadow 2.5s infinite;
    }}
    div[data-testid="stSidebar"] .stButton:first-of-type > button:hover {{
        box-shadow: 0 2px 0 {shadow_color};
        transform: translateY(2px);
        animation: none; /* Pause animation on hover for a direct interaction feel */
    }}
    """

def _get_expander_css(secondary_color: str) -> str:
    """Generates CSS to style st.expander components like Lego bricks."""
    shadow_color = _darken_color(secondary_color, 0.35)
    return f"""
    /* Style for all expanders in the app */
    div[data-testid="stExpander"] {{
        border: none !important;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        border-radius: 5px;
    }}
    div[data-testid="stExpander"] > details {{
        border-radius: 5px;
    }}
    div[data-testid="stExpander"] > details > summary {{
        background-color: {secondary_color};
        color: #1B1B1B; /* Dark text for yellow background */
        border: 2px solid {shadow_color};
        border-radius: 5px;
        font-weight: bold;
    }}
    div[data-testid="stExpander"] > details > summary:hover {{
        background-color: {_darken_color(secondary_color, 0.1)};
    }}
    div[data-testid="stExpander"] > details > summary::after {{
        color: #1B1B1B; /* Make dropdown arrow dark */
    }}
    """

def _get_slider_css(primary_color: str) -> str:
    """Generates CSS to style st.slider to look like Lego bricks."""
    shadow_color = _darken_color(primary_color, 0.3)
    return f"""
    /* Style for all sliders */
    div[data-testid="stSlider"] div[role="slider"] {{
        background-color: {primary_color};
        border: 2px solid {shadow_color};
        box-shadow: inset 1px 1px 2px rgba(0,0,0,0.25);
        border-radius: 50%; /* Make the handle a stud */
        width: 20px; /* Stud size */
        height: 20px; /* Stud size */
    }}
    div[data-testid="stSlider"] div[role="slider"]:hover {{
        background-color: {_darken_color(primary_color, 0.1)};
    }}
    /* Slider track */
    div[data-testid="stSlider"] > div > div:nth-child(2) > div {{
        background: linear-gradient(to right, {primary_color} var(--value), #E0E0E0 var(--value));
    }}
    """

def _get_tabs_css(secondary_color: str) -> str:
    """Generates CSS to style st.tabs to look like Lego bricks."""
    shadow_color = _darken_color(secondary_color, 0.35)
    hover_color = _darken_color(secondary_color, 0.1)
    rgb_secondary = _hex_to_rgb(secondary_color)
    return f"""
    /* Style for all tabs */
    div[data-testid="stTabs"] > div[role="tablist"] {{
        border-bottom: 2px solid {shadow_color};
        gap: 5px;
    }}
    div[data-testid="stTabs"] button[role="tab"] {{
        background-color: #F0F2F6; /* Light gray for inactive tabs */
        border: 2px solid #D0D0D0;
        border-bottom: none;
        border-radius: 5px 5px 0 0;
        transition: all 0.1s ease-in-out;
        padding: 10px 15px;
    }}
    div[data-testid="stTabs"] button[role="tab"]:hover {{
        background-color: {hover_color};
        color: #1B1B1B;
    }}
    div[data-testid="stTabs"] button[aria-selected="true"] {{
        background-color: {secondary_color};
        color: #1B1B1B;
        border: 2px solid {shadow_color};
        border-bottom: 2px solid {secondary_color}; /* Connects with content area */
        box-shadow: 0 0 15px rgba({rgb_secondary}, 0.6); /* Added glow effect */
    }}
    """

def _get_selectbox_css(input_bg_color: str) -> str:
    """Generates CSS to style st.selectbox to match the theme."""
    shadow_color = _darken_color(input_bg_color, 0.2)
    return f"""
    /* Style for all selectboxes */
    div[data-testid="stSelectbox"] > div {{
        background-color: {input_bg_color};
        border: 2px solid {shadow_color};
        border-radius: 5px;
    }}
    /* Style for the dropdown arrow */
    div[data-testid="stSelectbox"] svg {{
        color: #1B1B1B;
    }}
    """
    
def _get_text_input_css(input_bg_color: str, primary_color: str) -> str:
    """Generates CSS to style text inputs like Lego base plates."""
    return f"""
    /* Style for all text inputs and text areas */
    div[data-testid="stTextInput"] > div > div > input,
    div[data-testid="stTextArea"] > div > div > textarea {{
        background-color: {input_bg_color};
        border: 2px solid {_darken_color(input_bg_color, 0.2)};
        border-radius: 5px;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }}
    /* Focus effect for text inputs and text areas */
    div[data-testid="stTextInput"] > div > div > input:focus,
    div[data-testid="stTextArea"] > div > div > textarea:focus {{
        border-color: {primary_color};
        box-shadow: 0 0 0 2px rgba({_hex_to_rgb(primary_color)}, 0.3);
        outline: none;
    }}
    """
    
def _get_separator_css() -> str:
    """Generates CSS for a separator that looks like Lego studs."""
    return """
    .lego-separator {
        width: 100%;
        display: flex;
        justify-content: space-around;
        padding: 10px 0;
        margin: 20px 0;
    }

    .lego-stud {
        width: 14px;
        height: 14px;
        border-radius: 50%;
        box-shadow:
            inset 1px 1px 2px rgba(0, 0, 0, 0.2),
            1px 1px 3px rgba(0, 0, 0, 0.1);
        transition: transform 0.2s ease-in-out, background-color 0.2s ease-in-out;
    }

    .lego-stud:hover {
        transform: scale(1.2);
        cursor: pointer;
    }

    .lego-stud.red { background-color: #E53935; }
    .lego-stud.blue { background-color: #1E88E5; }
    .lego-stud.yellow { background-color: #FDD835; }
    .lego-stud.green { background-color: #43A047; }
    .lego-stud.gray { background-color: #E0E0E0; }
    """

def _get_comic_layout_css() -> str:
    """Generates CSS for the comic book story layout."""
    return """
    .comic-row {
        margin-bottom: 1.5rem; /* Space between rows of panels */
        padding: 20px; /* Add padding to contain the background and offset panels */
        border-radius: 8px; /* Give the row a slight rounding */
        background-color: var(--row-bg-color, transparent); /* Use dynamic color */
        transition: background-color 0.5s ease;
    }
    /* --- New styles for dynamic, "angled" panel effect --- */
    .comic-row-offset > [data-testid="stHorizontalBlock"] > div:nth-child(1) {
        transform: translateY(-15px);
        transition: transform 0.4s ease-out;
    }
    .comic-row-offset > [data-testid="stHorizontalBlock"] > div:nth-child(2) {
        transform: translateY(15px);
        transition: transform 0.4s ease-out;
    }
    .comic-text-panel {
        background-color: #FFFADD; /* Classic comic narration box color */
        border: 3px solid #1B1B1B; /* Solid black border */
        border-radius: 5px;
        padding: 1rem 1.5rem;
        position: relative;
        display: flex;
        flex-direction: column;
        justify-content: center;
        height: 100%; /* Make it fill the column height */
        box-shadow: 0 2px 5px rgba(0,0,0,0.15); /* Softer shadow for a paper-like feel */
    }
    .narration-icon { /* Base style for narration icon */
        position: absolute;
        top: 5px;
        right: 10px;
        margin: 0;
        opacity: 0.8;
        font-size: 1.2rem;
        color: #1B1B1B; /* Always dark for the light panel background */
        text-shadow: 0 0 3px rgba(0,0,0,0.5);
    }
    .narration-icon.narrated { /* Style for narrated scenes */
        opacity: 1;
    }
    .narration-icon.not-narrated { /* Style for scenes ready to narrate */
        opacity: 0.6;
    }
    .comic-text-content {
        padding-top: 0.5rem;
    }
    /* Ensure text is always dark and readable on the light panel background */
    .comic-text-panel h1, .comic-text-panel h2, .comic-text-panel h3,
    .comic-text-panel h4, .comic-text-panel h5, .comic-text-panel h6,
    .comic-text-panel p, .comic-text-panel span, .comic-text-panel div {
        color: #1B1B1B !important;
        text-shadow: none; /* Remove shadow for cleaner text on a light background */
    }
    /* Style for the image panels */
    div[data-testid="stImage"] > img {
        border-radius: 5px;
        border: 4px solid var(--panel-color); /* Use the dynamic color for a thick border */
        box-shadow: 0 4px 10px rgba(0,0,0,0.1); /* A softer shadow */
        object-fit: cover; /* Ensures image covers the area, cropping if necessary */
        max-height: 400px; /* Set a max-height to prevent overly tall images */
        width: 100%; /* Ensure it fills the container width */
    }
    /* New style for full-bleed images */
    .comic-bleed-image {
        width: 100vw;
        position: relative;
        left: 50%;
        right: 50%;
        margin-left: -50vw;
        margin-right: -50vw;
    }
    .comic-bleed-image div[data-testid="stImage"] > img {
        border-radius: 0; /* No rounded corners for bleed images */
        border-left: none;
        border-right: none;
        max-height: 350px; /* Control height of bleed images */
    }
    """

def _get_filler_element_css() -> str:
    """Generates CSS for the decorative filler elements in empty columns."""
    return """
    .filler-element {
        display: flex;
        justify-content: center;
        align-items: center;
        height: 100%;
        opacity: 0.25;
        font-family: 'Legothick', sans-serif;
        user-select: none; /* Make text unselectable */
    }
    .filler-element span {
        color: #A0A0A0;
        font-size: 3.5rem;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
        transform: rotate(-10deg);
    }
    """

def _get_font_css() -> str:
    """
    Generates CSS to import and apply a custom font.
    NOTE: The user must place the font file in 'static/Legothick.ttf'
    relative to the main app.py file.
    """
    font_path = "static/Legothick.ttf"
    font_data_uri = _encode_font(font_path)

    if not font_data_uri:
        # Fallback if font is not found, so the app doesn't break.
        return "/* Font file not found at static/Legothick.ttf */"

    return f"""
    @font-face {{
        font-family: 'Legothick';
        src: url('{font_data_uri}') format('truetype');
    }}
    h1, h2, h3, .stButton > button, div[data-testid="stExpander"] > details > summary {{
        font-family: 'Legothick', sans-serif !important;
    }}
    """



def _get_checkbox_radio_css(primary_color: str) -> str:
    """Generates CSS to style st.checkbox and st.radio to look like Lego studs/bricks."""
    shadow_color = _darken_color(primary_color, 0.3)
    return f"""
    /* Base styles for both checkbox and radio */
    div[data-baseweb="checkbox"], div[data-baseweb="radio"] {{
        margin-bottom: 5px;
    }}
    div[data-baseweb="checkbox"] label, div[data-baseweb="radio"] label {{
        display: flex;
        align-items: center;
        cursor: pointer;
        padding: 5px 0;
    }}

    /* Hide native input */
    div[data-baseweb="checkbox"] input[type="checkbox"],
    div[data-baseweb="radio"] input[type="radio"] {{
        position: absolute;
        opacity: 0;
        width: 0;
        height: 0;
    }}

    /* Custom indicator for checkbox (square brick) */
    div[data-baseweb="checkbox"] label > div:first-child {{
        position: relative;
        width: 20px;
        height: 20px;
        border: 2px solid {shadow_color};
        border-radius: 3px;
        background-color: #F0F2F6; /* Light gray for unchecked */
        margin-right: 10px;
        transition: all 0.2s ease;
        box-shadow: inset 1px 1px 2px rgba(0,0,0,0.1);
    }}
    /* Checked state for checkbox */
    div[data-baseweb="checkbox"] input[type="checkbox"]:checked + div:first-child {{
        background-color: {primary_color};
        border-color: {shadow_color};
    }}
    /* Checkmark for checkbox */
    div[data-baseweb="checkbox"] input[type="checkbox"]:checked + div:first-child::after {{
        content: '✓';
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        color: white;
        font-size: 14px;
        font-weight: bold;
    }}

    /* Custom indicator for radio (round stud) */
    div[data-baseweb="radio"] label > div:first-child {{
        position: relative;
        width: 20px;
        height: 20px;
        border: 2px solid {shadow_color};
        border-radius: 50%; /* Round */
        background-color: #F0F2F6; /* Light gray for unchecked */
        margin-right: 10px;
        transition: all 0.2s ease;
        box-shadow: inset 1px 1px 2px rgba(0,0,0,0.1);
    }}
    /* Checked state for radio */
    div[data-baseweb="radio"] input[type="radio"]:checked + div:first-child {{
        background-color: {primary_color};
        border-color: {shadow_color};
    }}
    /* Inner dot for radio */
    div[data-baseweb="radio"] input[type="radio"]:checked + div:first-child::after {{
        content: '';
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: white;
    }}
    """

def _get_header_metric_css(secondary_color: str) -> str:
    """Generates CSS to style the st.metric component like a Lego block."""
    shadow_color = _darken_color(secondary_color, 0.35)
    return f"""
    div[data-testid="stMetric"] {{
        background-color: {secondary_color};
        border: 2px solid {shadow_color};
        border-radius: 5px;
        padding: 10px 15px;
        text-align: center;
        box-shadow: 0 2px 0 {shadow_color};
        color: #1B1B1B; /* Ensure text inside is dark */
    }}
    /* Target the label inside the metric */
    div[data-testid="stMetric"] > div > div:nth-child(1) {{
        color: #1B1B1B;
    }}
    /* Target the value inside the metric */
    div[data-testid="stMetric"] > div > div:nth-child(2) p {{
        color: #1B1B1B;
        font-size: 2.5rem; /* Make the number bigger */
        font-weight: bold;
    }}
    """

def _get_sidebar_footer_css() -> str:
    """Generates CSS to style the sidebar footer like a Lego tile."""
    return """
    .lego-footer {
        background-color: #F0F2F6; /* Light gray tile */
        border: 2px solid #D0D0D0;
        border-radius: 5px;
        padding: 8px;
        text-align: center;
        font-size: 0.8em;
        color: #555;
        font-weight: bold;
        box-shadow: inset 0 1px 2px rgba(0,0,0,0.1);
        margin-top: 50px; /* Give it some space from the nav */
    }
    """

def _get_option_menu_enhancements_css() -> str:
    """Adds extra CSS for the option menu that can't be done via the styles dict."""
    return """
    /* Add a subtle 'push' effect on hover for nav links */
    ul[role="menu"] li a[role="menuitem"]:hover {
        transform: translateX(3px);
    }
    """

def _get_tooltip_css(secondary_color: str) -> str:
    """Generates CSS to style tooltips with a Lego theme."""
    shadow_color = _darken_color(secondary_color, 0.35)
    return f"""
    div[data-baseweb="tooltip"] {{
        background-color: {secondary_color} !important;
        color: #1B1B1B !important;
        border: 2px solid {shadow_color} !important;
        border-radius: 5px !important;
        font-family: 'Legothick', sans-serif !important;
        font-size: 14px !important;
        box-shadow: 0 2px 0 {shadow_color} !important;
        padding: 5px 8px !important;
    }}
    """

def _get_scrollbar_css(primary_color: str) -> str:
    """Generates CSS to style the scrollbar with a Lego theme."""
    shadow_color = _darken_color(primary_color, 0.3)
    return f"""
    /* Works on Firefox */
    * {{
        scrollbar-width: thin;
        scrollbar-color: {primary_color} #F0F2F6;
    }}

    /* Works on Chrome, Edge, and Safari */
    ::-webkit-scrollbar {{
        width: 12px;
    }}
    ::-webkit-scrollbar-track {{
        background: #F0F2F6;
        border-radius: 10px;
    }}
    ::-webkit-scrollbar-thumb {{
        background-color: {primary_color};
        border-radius: 10px;
        border: 3px solid #F0F2F6;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background-color: {shadow_color};
    }}
    """

def _get_utility_button_css() -> str:
    """Generates CSS to style utility buttons like 'Undo' differently."""
    # Using a more neutral Lego color like blue for utility actions
    button_color = "#0055A4" # Lego Blue
    shadow_color = _darken_color(button_color, 0.35)
    return f"""
    /* Target utility buttons specifically by their keys */
    div[data-testid="stButton-undo_button"] > button, /* Scene Tab */
    div[data-testid="stButton-clear_story_button"] > button /* Sidebar */ {{
        background-color: {button_color};
        color: white;
        border: 2px solid {shadow_color};
        box-shadow: 0 2px 0 {shadow_color};
    }}
    div[data-testid="stButton-undo_button"] > button:hover,
    div[data-testid="stButton-clear_story_button"] > button:hover {{
        background-color: {_darken_color(button_color, 0.1)};
        box-shadow: 0 1px 0 {shadow_color};
        transform: translateY(1px);
    }}
    div[data-testid="stButton-undo_button"] > button:disabled,
    div[data-testid="stButton-clear_story_button"] > button:disabled {{
        background-color: #A0A0A0;
        color: #D0D0D0;
        border-color: #808080;
        box-shadow: none;
    }}
    """

def _get_print_css() -> str:
    """Generates CSS to create a print-friendly version of the story."""
    return """
    @media print {
        /* Hide everything by default */
        body * {
            visibility: hidden;
        }
        /* Make only the printable area and its contents visible */
        #printable-story-area, #printable-story-area * {
            visibility: visible;
        }
        #printable-story-area {
            position: absolute;
            left: 20px;
            top: 20px;
            width: calc(100% - 40px); /* Add some margin */
        }
        .comic-row {
            page-break-inside: avoid; /* Try to keep panels on the same page */
        }
        /* Hide narration icons and audio players */
        .narration-icon, div[data-testid="stAudio"] {
            display: none !important;
        }
    }
    """

def _get_animation_css() -> str:
    """Generates CSS for animations like fade-in."""
    return """
    @keyframes fade-in {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .newly-added {
        animation: fade-in 0.5s ease-out;
    }
    """

def _get_gallery_css() -> str:
    """Generates CSS for the inspiration gallery."""
    return """
    .inspiration-gallery-container {
        background-color: #F0F2F6; /* Light gray background */
        border: 2px solid #D0D0D0;
        border-radius: 10px;
        padding: 1rem 1.5rem 1.5rem 1.5rem;
        margin-top: 40px;
    }
    .inspiration-gallery-container h3 {
        border-bottom: 2px solid #D0D0D0;
        padding-bottom: 0.5rem;
        margin-bottom: 1rem;
    }
    .gallery-item {
        border-radius: 5px;
        overflow: hidden;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        transition: transform 0.2s ease-in-out, box-shadow 0.2s ease-in-out;
        margin-bottom: 1rem; /* Space between rows */
    }
    .gallery-item:hover {
        transform: scale(1.05);
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    .gallery-item img {
        width: 100%;
        height: auto;
        display: block;
    }
    """

def _get_secondary_action_button_css() -> str:
    """Generates CSS for secondary action buttons like 'Suggest Prompt'."""
    # Using a Lego green for this action
    button_color = "#00923F" # Lego Green
    shadow_color = _darken_color(button_color, 0.35)
    return f"""
    /* Target the suggest prompt buttons specifically by their keys */
    div[data-testid="stButton-suggest_prompt_button"] > button, /* Scene Tab */
    div[data-testid="stButton-suggest_text_button"] > button,   /* Scene Tab */
    div[data-testid="stButton-suggest_chars"] > button,         /* Builder Tab */
    div[data-testid="stButton-suggest_setting"] > button,      /* Builder Tab */
    div[data-testid="stButton-suggest_plot"] > button,          /* Builder Tab */
    div[data-testid="stButton-suggest_style"] > button          /* Builder Tab */
    {{
        background-color: {button_color};
        color: white;
        border: 2px solid {shadow_color};
        box-shadow: 0 2px 0 {shadow_color};
        font-size: 0.9rem !important; /* Make text slightly smaller to fit */
    }}
    div[data-testid="stButton-suggest_prompt_button"] > button:hover,
    div[data-testid="stButton-suggest_text_button"] > button:hover {{
        background-color: {_darken_color(button_color, 0.1)};
        box-shadow: 0 1px 0 {shadow_color};
        transform: translateY(1px);
    }}
    """

def _get_builder_summary_css(secondary_color: str) -> str:
    """Generates CSS for the builder summary panel."""
    border_color = _darken_color(secondary_color, 0.2)
    bg_color = '#FDF5E6' # Parchment/Old Lace color
    clip_color = '#555555' # Dark gray for the clip
    return f"""
    .builder-summary-container {{
        background-color: {bg_color};
        border: 1px solid #D3CBB8; /* A soft brown border */
        border-radius: 10px;
        padding: 2.5rem 1.5rem 1.5rem 1.5rem; /* More padding at the top for the clip */
        position: sticky; /* Make it stick on scroll */
        top: 60px; /* Adjust based on header height */
        box-shadow: 3px 3px 10px rgba(0,0,0,0.1);
    }}
    /* The 'clip' holding the blueprint */
    .builder-summary-container::before {{
        content: '';
        position: absolute;
        top: 10px;
        left: 50%;
        transform: translateX(-50%);
        width: 80px;
        height: 20px;
        background-color: {clip_color};
        border: 2px solid {_darken_color(clip_color)};
        border-radius: 3px;
        box-shadow: 0 2px 0 {_darken_color(clip_color)};
    }}
    .builder-summary-container h3 {{
        border-bottom: 2px dashed #BBAA99; /* Dashed line like a perforation */
        padding-bottom: 0.5rem;
        margin-bottom: 0.5rem;
        color: #4A4A4A; /* Darker text */
    }}
    /* Override default expander styles just for this container */
    .builder-summary-container div[data-testid="stExpander"] {{
        border: none;
        background-color: transparent;
        box-shadow: none;
        margin-top: 5px;
    }}
    .builder-summary-container div[data-testid="stExpander"] p {{
        font-size: 0.9rem;
        background-color: rgba(255, 255, 255, 0.4);
        padding: 0.5rem;
        border-radius: 4px;
    }}
    """

def _get_welcome_page_css() -> str:
    """Generates CSS for the welcome page hero section and step cards."""
    return """
    .welcome-hero-container {
        text-align: left;
        padding: 2rem;
        background: #F0F2F6; /* Light gray baseplate color */
        border: 2px solid #D0D0D0;
        border-radius: 15px;
        margin-bottom: 2rem;
        box-shadow: 0 5px 15px rgba(0,0,0,0.05);
        display: flex;
        align-items: center;
    }
    .welcome-hero-container h1, .welcome-hero-container h5 {
        color: #1B1B1B;
        text-shadow: none;
    }
    .welcome-hero-container img {
        border-radius: 10px;
    }
    .lego-step-card {
        border: none;
        border-radius: 8px;
        padding: 1.2rem 1rem;
        margin-bottom: 1rem;
        transition: transform 0.2s ease-in-out, box-shadow 0.2s ease-in-out;
        min-height: 220px; /* Ensure cards have same height */
        display: flex;
        flex-direction: column;
        align-items: center;
        text-align: center;
        color: white;
    }
    .lego-step-card h4, .lego-step-card p {
        color: white;
    }
    .lego-step-card:hover {
        transform: translateY(-5px); /* Lift effect */
    }
    .lego-step-card-red { background-color: #E3000B; box-shadow: 0 4px 0 #a60008; }
    .lego-step-card-red:hover { box-shadow: 0 6px 0 #a60008; }

    .lego-step-card-blue { background-color: #0055A4; box-shadow: 0 4px 0 #003363; }
    .lego-step-card-blue:hover { box-shadow: 0 6px 0 #003363; }

    .lego-step-card-green { background-color: #00923F; box-shadow: 0 4px 0 #00642b; }
    .lego-step-card-green:hover { box-shadow: 0 6px 0 #00642b; }

    .lego-step-card-yellow { background-color: #FFCF00; box-shadow: 0 4px 0 #d4ac00; }
    .lego-step-card-yellow h4, .lego-step-card-yellow p { color: #1B1B1B; } /* Dark text for yellow */
    .lego-step-card-yellow:hover { box-shadow: 0 6px 0 #d4ac00; }

    .lego-step-card-gray { background-color: #A0A0A0; box-shadow: 0 4px 0 #7d7d7d; }
    .lego-step-card-gray:hover { box-shadow: 0 6px 0 #7d7d7d; }

    .lego-step-card p {
        font-size: 0.9rem;
        flex-grow: 1; /* Allows text to take up space, pushing icon/title up */
    }
    .lego-step-icon {
        font-size: 3rem; /* Large icon */
        margin-bottom: 0.5rem;
    }
    """

def _get_danger_button_css() -> str:
    """Generates CSS for destructive action buttons like 'Clear Story'."""
    # A more urgent, darker red for danger actions
    button_color = "#C91A0B"
    shadow_color = _darken_color(button_color, 0.4)
    return f"""
    /* This CSS is no longer needed as the confirmation dialog is removed. */
    /* Keeping it empty or removing the function entirely would be options. */
    /* For now, it's an empty style block. */
    /* div[data-testid="stButton-confirm_clear_button"] > button {{
        background-color: {button_color};
        color: white;
        border: 2px solid {shadow_color};
        box-shadow: 0 2px 0 {shadow_color};
    }}
    div[data-testid="stButton-confirm_clear_button"] > button:hover {{
        background-color: {_darken_color(button_color, 0.1)};
        box-shadow: 0 1px 0 {shadow_color};
        transform: translateY(1px);
        color: white;
    }} */
    """

def _get_reveal_button_css() -> str:
    """Generates CSS for the 'Reveal Secret' button under images."""
    button_color = "#4A90E2"  # A nice, inquisitive blue
    shadow_color = _darken_color(button_color, 0.35)
    return f"""
    /* Target the reveal secret buttons specifically by their keys */
    div[data-testid^="stButton-lore_"] > button {{
        background-color: {button_color};
        color: white;
        border: 1px solid {shadow_color};
        box-shadow: 0 2px 0 {shadow_color};
        font-size: 0.8rem !important;
        padding: 2px 8px !important;
        margin-top: -10px; /* Pull it up closer to the image */
        border-radius: 15px; /* Pill shape */
        transition: all 0.1s ease-in-out;
    }}
    div[data-testid^="stButton-lore_"] > button:hover {{
        background-color: {_darken_color(button_color, 0.1)};
        transform: translateY(1px);
        box-shadow: 0 1px 0 {shadow_color};
    }}
    """

def _get_app_background_css() -> str:
    """Generates CSS for app-wide background textures."""
    # A very subtle noise texture for the sidebar to give it a 'plastic' feel
    # The SVG is a tiny, repeating noise pattern, base64 encoded.
    # Opacity increased to 0.1 for a more noticeable texture.
    noise_svg = "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI1MCIgaGVpZ2h0PSI1MCI+PGZpbHRlciBpZD0iYSI+PGZlVHVyYnVsZW5jZSB0eXBlPSJmcmFjdGFsTm9pc2UiIGJhc2VGcmVxdWVuY3k9Ii42IiBzdGl0Y2hUaWxlcz0ic3RpdGNoIi8+PC9maWx0ZXI+PHJlY3Qgd2lkdGg9IjEwMCUiIGhlaWdodD0iMTAwJSIgZmlsdGVyPSJ1cmwoI2EpIiBvcGFjaXR5PSIwLjEiLz48L3N2Zz4="
    # A more distinct gray for the background to ensure studs are visible.
    bg_color = "#E5E5E5"
    
    return f"""
    /* Main app background with stud pattern */
    [data-testid="stAppViewContainer"] > .main {{
        background-color: {bg_color};
        background-image:
            radial-gradient(rgba(0,0,0,0.12) 15%, transparent 16%), /* Made dots more visible */
            radial-gradient(rgba(0,0,0,0.12) 15%, transparent 16%);
        background-size: 20px 20px;
        background-position: 0 0, 10px 10px;
        box-shadow: inset 0 0 80px rgba(0,0,0,0.08); /* Add a subtle inner vignette for depth */
    }}
    /* Sidebar with a subtle plastic texture, applied directly */
    [data-testid="stSidebar"] > div:first-child {{
        background-image: url('{noise_svg}');
    }}
    """

def _encode_font(font_path: str) -> str:
    """Loads a font file and returns it as a base64 encoded data URI."""
    try:
        path = Path(font_path)
        # Determine mime type from file extension (e.g., 'ttf')
        mime_type = f"font/{path.suffix.lstrip('.')}"
        with open(path, "rb") as f:
            data = base64.b64encode(f.read()).decode("utf-8")
        return f"data:{mime_type};base64,{data}"
    except (FileNotFoundError, OSError):
        # Don't raise an error, just return empty so we can have a fallback.
        return ""

def _encode_audio(audio_path: str) -> str:
    """Loads an audio file and returns it as a base64 encoded data URI."""
    try:
        path = Path(audio_path)
        # Determine mime type from file extension (e.g., 'mp3', 'wav')
        mime_type = f"audio/{path.suffix.lstrip('.')}"
        with open(path, "rb") as f:
            data = base64.b64encode(f.read()).decode("utf-8")
        return f"data:{mime_type};base64,{data}"
    except (FileNotFoundError, OSError):
        # Log to the terminal if the file is not found, for easier debugging.
        print(f"WARNING: Audio file not found or could not be read: {audio_path}")
        return ""

def _get_button_sound_html() -> str:
    """
    Generates HTML with embedded JS to play sounds on button clicks.
    Audio files are loaded from 'assets/sound/'.
    """
    click_sound_path = "assets/sound/lego_click.mp3"
    undo_sound_path = "assets/sound/lego_undo.mp3"
    nav_sound_path = "assets/sound/lego_nav.mp3" # New sound for navigation

    click_sound_data_uri = _encode_audio(click_sound_path)
    undo_sound_data_uri = _encode_audio(undo_sound_path)
    nav_sound_data_uri = _encode_audio(nav_sound_path)

    # Only inject script if at least one sound is available
    if not any([click_sound_data_uri, undo_sound_data_uri, nav_sound_data_uri]):
        return ""

    # Create audio elements
    audio_elements = ""
    if click_sound_data_uri:
        audio_elements += f'<audio id="lego-click-sound" src="{click_sound_data_uri}" preload="auto"></audio>'
    if undo_sound_data_uri:
        audio_elements += f'<audio id="lego-undo-sound" src="{undo_sound_data_uri}" preload="auto"></audio>'
    if nav_sound_data_uri:
        audio_elements += f'<audio id="lego-nav-sound" src="{nav_sound_data_uri}" preload="auto"></audio>'

    return f"""
    {audio_elements}
    <script>
        // Combined function to run all sound initializations
        function initializeSounds() {{
            const clickSound = document.getElementById("lego-click-sound");
            const undoSound = document.getElementById("lego-undo-sound");
            const navSound = document.getElementById("lego-nav-sound");

            // --- Navigation Sound ---
            if (navSound) {{
                const navLinks = parent.document.querySelectorAll('ul[role="menu"] li a[role="menuitem"]');
                navLinks.forEach(link => {{
                    if (link.dataset.soundAdded) return;
                    link.addEventListener("click", () => {{
                        navSound.currentTime = 0;
                        navSound.play().catch(e => console.error("Error playing nav sound:", e));
                    }});
                    link.dataset.soundAdded = "true";
                }});
            }} else {{
                console.log("Illumulus Sound: lego-nav-sound not found. Navigation will be silent.");
            }}

            // --- Undo Button Sound ---
            // We target the button by its test-id, which is more robust than checking text.
            if (undoSound) {{
                const undoButton = parent.document.querySelector('[data-testid="stButton-undo_button"] button');
                if (undoButton && !undoButton.dataset.soundAdded) {{
                    undoButton.addEventListener("click", () => {{
                        undoSound.currentTime = 0;
                        undoSound.play().catch(e => console.error("Error playing undo sound:", e));
                    }});
                    undoButton.dataset.soundAdded = "true";
                }}
            }} else {{
                console.log("Illumulus Sound: lego-undo-sound not found. Undo button will use default sound.");
            }}

            // --- Default Click Sound for other buttons ---
            if (clickSound) {{
                const allButtons = parent.document.querySelectorAll(".stButton > button");
                allButtons.forEach(button => {{
                    // Add sound only if it hasn't been handled by a more specific listener
                    if (button.dataset.soundAdded) return;
                    
                    button.addEventListener("click", () => {{
                        clickSound.currentTime = 0;
                        clickSound.play().catch(e => console.error("Error playing click sound:", e));
                    }});
                    button.dataset.soundAdded = "true";
                }});
            }}
        }}

        // Initial run and subsequent runs via MutationObserver for robustness in Streamlit
        const observer = new MutationObserver(() => initializeSounds());
        observer.observe(parent.document.body, {{ childList: true, subtree: true }});
        initializeSounds();
    </script>
    """

def get_lego_separator_html() -> str:
    """Generates HTML for a separator that looks like Lego studs. Assumes CSS is loaded globally."""
    return """
        <div class="lego-separator">
        <div class="lego-stud red"></div>
        <div class="lego-stud blue"></div>
        <div class="lego-stud yellow"></div>
        <div class="lego-stud green"></div>
        <div class="lego-stud gray"></div>
        <div class="lego-stud red"></div>
        <div class="lego-stud blue"></div>
        <div class="lego-stud yellow"></div>
    </div>"""

# def get_option_menu_styles() -> dict:
#     """Generates the style dictionary for the streamlit-option-menu component."""
#     settings = st.session_state.get("settings", {})
#     primary_color = settings.get("primaryColor", "#E3000B")
#     return {
#         "container": {"padding": "0!important", "background-color": "transparent"},
#         "icon": {"font-size": "22px"},
#         "nav-link": {
#             "font-size": "16px",
#             "text-align": "left",
#             "transition": "transform 0.1s ease-in-out", # Add transition for hover effect
#             "margin":"5px 0",
#             "--hover-color": "#F0F2F6"
#         },
#         "nav-link-selected": {
#             "background-color": primary_color,
#             "border": f"2px solid {_darken_color(primary_color)}",
#             "border-radius": "5px",
#         },
#     }

def get_option_menu_styles() -> dict:
    """Generates a Lego-inspired style dictionary for the streamlit-option-menu component."""
    settings = st.session_state.get("settings", {})
    primary_color = settings.get("primaryColor", "#E3000B")
    hover_color = "#F0F2F6"

    return {
        "container": {
            "padding": "0!important",
            "background-color": "transparent"
        },
        "icon": {
            "font-size": "22px",
            "color": "#555"
        },
        "nav-link": {
            "font-size": "16px",
            "text-align": "left",
            "margin": "6px 0",
            "padding": "8px 12px",
            "border-radius": "4px",
            "transition": "all 0.2s ease-in-out",
            "--hover-color": hover_color,
        },
        "nav-link-selected": {
            "background-color": primary_color,
            "border": f"2px solid {_darken_color(primary_color)}",
            "border-radius": "6px",
            "color": "white",
            "box-shadow": "0 2px 5px rgba(0,0,0,0.15)",
        },
    }

def load_global_styles():
    """Loads and injects all custom CSS styles for the app."""
    settings = st.session_state.get("settings", {})
    primary_color = settings.get("primaryColor", "#E3000B")
    secondary_color = settings.get("secondaryBackgroundColor", "#FFCF00") # Lego Yellow
    input_bg_color = settings.get("inputBackgroundColor", "#F0F2F6") # Light Gray

    all_css = f"""
    <style>
        {_get_app_background_css()}
        {_get_font_css()}
        {_get_lego_button_css(primary_color)}
        {_get_expander_css(secondary_color)}
        {_get_separator_css()}
        {_get_text_input_css(input_bg_color, primary_color)}
        {_get_comic_layout_css()}
        {_get_slider_css(primary_color)}
        {_get_tabs_css(secondary_color)}
        {_get_selectbox_css(input_bg_color)}
        {_get_checkbox_radio_css(primary_color)}
        {_get_header_metric_css(secondary_color)}
        {_get_sidebar_footer_css()}
        {_get_option_menu_enhancements_css()}
        {_get_tooltip_css(secondary_color)}
        {_get_scrollbar_css(primary_color)}
        {_get_utility_button_css()}
        {_get_animation_css()}
        {_get_gallery_css()}
        {_get_secondary_action_button_css()}
        {_get_builder_summary_css(secondary_color)}
        {_get_welcome_page_css()}
        {_get_danger_button_css()}
        {_get_reveal_button_css()}
        {_get_filler_element_css()}
    </style>
    """
    st.markdown(all_css, unsafe_allow_html=True)

    # Inject the audio player and JS for sound effects
    from streamlit.components.v1 import html
    html(_get_button_sound_html(), height=0, scrolling=False)