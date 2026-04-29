import streamlit as st

def central_box(content_func, *args, **kwargs):
    """
    Renders the main heading and all page content directly on the default Streamlit background. No white box.
    """
    st.markdown(
        """
        <style>
        .illumulus-heading {
            color: #18181b;
            font-size: 2.45rem;
            font-weight: bold;
            text-align: center;
            margin-bottom: 1rem;
            letter-spacing: 1px;
            text-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }
        .illumulus-field-heading {
            color: #222;
            font-size: 1.45rem;
            font-weight: bold;
            text-align: center;
            margin-bottom: 1rem;
            letter-spacing: 0.5px;
            text-shadow: 0 1px 4px rgba(0,0,0,0.08);
        }
        .illumulus-subtitle {
            text-align: center;
            color: #52525b;
            margin-top: -0.35rem;
            margin-bottom: 1.2rem;
            font-size: 0.96rem;
        }
        .illumulus-card {
            border: 1px solid #e4e4e7;
            border-radius: 12px;
            padding: 1rem 1rem 0.65rem;
            background: #ffffff;
            margin-bottom: 0.85rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        }
        .green-btn button {
            background-color: #22bb33 !important;
            color: #fff !important;
            font-weight: bold;
            border-radius: 8px !important;
            border: none !important;
            padding: 0.5rem 1.5rem !important;
            margin-top: 1rem;
            margin-bottom: 0.5rem;
            box-shadow: 0 2px 8px rgba(34,187,51,0.08);
            transition: background 0.2s;
        }
        .green-btn button:hover {
            background-color: #1e9c2f !important;
        }

        /* New styles for scene navigation buttons */
        .nav-button-container {
            padding-top: 2rem; /* Add space above buttons */
        }

        .nav-button-primary button {
            background-color: #22bb33;
            color: white;
            font-weight: bold;
            border: none;
            border-radius: 8px;
            padding: 0.6rem 1.5rem;
            width: 100%;
            box-shadow: 0 2px 8px rgba(34,187,51,0.1);
            transition: background-color 0.2s ease;
        }
        .nav-button-primary button:hover {
            background-color: #1e9c2f;
        }

        .nav-button-secondary button {
            background-color: #fafafa;
            color: #444;
            border: 1px solid #ddd;
            border-radius: 8px;
            padding: 0.6rem 1.5rem;
            width: 100%;
            transition: background-color 0.2s ease, border-color 0.2s ease;
        }
        .nav-button-secondary button:hover {
            background-color: #f0f0f0;
            border-color: #ccc;
            color: #333;
        }
        .story-text {
            color: #18181b;
            font-size: 1.06rem;
            line-height: 1.72;
            letter-spacing: 0.1px;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div class="illumulus-heading">Project Illumulus</div>', unsafe_allow_html=True)
    st.markdown('<div class="illumulus-subtitle">Create visual stories with AI-assisted scene generation</div>', unsafe_allow_html=True)
    content_func(*args, **kwargs) 