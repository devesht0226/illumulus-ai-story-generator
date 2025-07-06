import streamlit as st
from PIL import Image
import requests
import io
import json
import tempfile
import os


def render_page():
    st.title("📸 Capture Your Character")

    # ✅ Initialize session state
    if "char_name" not in st.session_state:
        st.session_state["char_name"] = ""

    if "char_age" not in st.session_state:
        st.session_state["char_age"] = "Not set"

    if "char_expression" not in st.session_state:
        st.session_state["char_expression"] = "Not set"

    if "char_num_persons" not in st.session_state:
        st.session_state["char_num_persons"] = 1

    if "char_all_faces" not in st.session_state:
        st.session_state["char_all_faces"] = []

    # 📝 Name input
    st.text_input(
        "Name",
        key="char_name",
        placeholder="Enter names like: Alice, Bob, Charlie",
        help="Separate multiple names with commas if needed."
    )

    # 🎥 Webcam capture
    captured_image = st.camera_input("Capture Image")

    # 🔒 Privacy notice
    st.markdown(
        "<div style='color: gray; font-size: 0.9rem; margin-top: -0.5rem;'>"
        "ℹ️ Your image is processed temporarily and <u>not saved</u>."
        "</div>",
        unsafe_allow_html=True
    )

    if captured_image:
        st.image(captured_image, caption="Captured Image")

        image = Image.open(captured_image)
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG")
        buffered.seek(0)

        files = {'file': ('captured.jpg', buffered, 'image/jpeg')}
        api_url = "http://localhost:8000/analyze"

        with st.spinner("Analyzing..."):
            try:
                response = requests.post(api_url, files=files)
                response.raise_for_status()
                result = response.json()

                st.success(f"✅ Detected {result['num_people']} person(s)")

                if result["results"]:
                    st.session_state["char_num_persons"] = result["num_people"]
                    st.session_state["char_all_faces"] = result["results"]

                    # Save to temp file
                    temp_path = os.path.join(tempfile.gettempdir(), "deepface_analysis_results.json")
                    with open(temp_path, "w", encoding="utf-8") as f:
                        json.dump({
                            "char_name": st.session_state.get("char_name", ""),
                            "num_people": result["num_people"],
                            "faces": result["results"]
                        }, f, indent=2)

                    st.success("📝 Analysis saved to temporary file.")

                    # 🧍 Show name once, not per character
                    if st.session_state["char_name"]:
                        st.markdown(f"**🧍 Name(s):** {st.session_state['char_name']}")
                        st.markdown("---")

                    #  Show all detected faces
                    for idx, face in enumerate(result["results"]):
                        st.subheader(f" Person {idx + 1}")
                        st.write(f"**Age Range:** {face['age_range']}")
                        st.write(f"**Emotion:** {face['emotion'].capitalize()}")
                        st.write(f"**Confidence:** {face.get('confidence', 'N/A')}")
                        st.markdown("---")

                    # Store first face separately
                    first_face = result["results"][0]
                    st.session_state["char_age"] = first_face["age_range"]
                    st.session_state["char_expression"] = first_face["emotion"].capitalize()

                else:
                    st.warning("⚠️ No face detected.")
                    st.session_state["char_age"] = "Unknown"
                    st.session_state["char_expression"] = "Neutral"
                    st.session_state["char_num_persons"] = 1

            except Exception as e:
                st.error(f"API Error: {e}")
                st.session_state["char_age"] = "Unknown"
                st.session_state["char_expression"] = "Neutral"
                st.session_state["char_num_persons"] = 1

    # ➡️ Navigation button
    st.markdown('<div style="display: flex; justify-content: center; align-items: center; margin-top: 2rem;">', unsafe_allow_html=True)
    if st.button("Next ➡️", key="camera_next", use_container_width=False):
        st.session_state.page_idx = 2  # Genre page
        # st.experimental_rerun() < depreceated asset>
    st.markdown('</div>', unsafe_allow_html=True)
