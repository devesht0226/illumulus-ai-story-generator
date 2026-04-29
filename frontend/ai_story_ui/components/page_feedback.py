import streamlit as st
from .layout import central_box
from fpdf import FPDF
from PIL import Image, ImageOps
import os
import re
import time
import uuid
import csv
import json
import tempfile
import sys
import subprocess
import os
from PyPDF2 import PdfReader, PdfWriter
# Paths to logos
WEBIS_LOGO = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../webis_logo.png'))
BAUHAUS_LOGO = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../Bauhaus-Universität_Weimar_logo.png'))
# Path to story markdown
# STORY_MD = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../only_agents/final_story_with_images.md'))
# Base path for story images
STORY_IMG_BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../only_agents/'))
GENERATED_STORIES_BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../only_agents/generated_stories/'))

# No session state modifications needed


def parse_story_md(md_path):
    paragraphs = []
    images = []
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()
    # Split by paragraphs
    para_blocks = re.split(r'### Paragraph \d+', content)
    for block in para_blocks:
        if not block.strip():
            continue
        # Find image path
        img_match = re.search(r'!\[.*?\]\((.*?)\)', block)
        img_path = os.path.join(STORY_IMG_BASE, img_match.group(1)) if img_match else None
        # Remove image markdown
        text = re.sub(r'!\[.*?\]\(.*?\)', '', block).strip()
        # Remove 'Webis/SDXL Image:' line
        text = re.sub(r'🎨.*Image:', '', text).strip()
        if text:
            paragraphs.append(text)
            images.append(img_path)
    return paragraphs, images


def clean_text_for_pdf(text):
    # Replace common Unicode punctuation with ASCII equivalents
    replacements = {
        '\u2013': '-',  # en dash
        '\u2014': '-',  # em dash
        '\u2015': '-',  # horizontal bar
        '\u2018': "'",  # left single quote
        '\u2019': "'",  # right single quote
        '\u201c': '"',  # left double quote
        '\u201d': '"',  # right double quote
        '\u2026': '...',  # ellipsis
        '\u2012': '-',  # figure dash
        '\u2010': '-',  # hyphen
        '\u2011': '-',  # non-breaking hyphen
        '\u00a0': ' ',  # non-breaking space
        '\u200b': '',   # zero-width space
        '\u2022': '*',  # bullet
        '\u2122': '(TM)', # trademark
        '\u00ae': '(R)',  # registered
        '\u00a9': '(C)',  # copyright
    }
    for uni, ascii_char in replacements.items():
        text = text.replace(uni, ascii_char)
    # Replace any remaining non-latin-1 characters with '?'
    return text.encode('latin-1', 'replace').decode('latin-1')


def crop_to_aspect(img_path, target_size):
    try:
        img = Image.open(img_path)
        # Use Resampling.LANCZOS instead of deprecated Image.ANTIALIAS
        from PIL import Image
        img = ImageOps.fit(img, target_size, Image.Resampling.LANCZOS)
        temp_path = img_path + "_cropped_temp.jpg"
        img.save(temp_path)
        return temp_path
    except Exception:
        return img_path


def generate_storybook_pdf(title, author, scenes, cover_img, webis_logo, bauhaus_logo):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=18)
    # Cover page (updated for professional look)
    pdf.add_page()
    border_x = 25
    border_y = 25
    border_w = 160
    border_h = 200  # Increased for better balance

    # Draw border
    pdf.set_draw_color(0, 0, 0)
    pdf.set_line_width(0.5)
    pdf.rect(border_x, border_y, border_w, border_h)

    # Larger, centered image inside border
    img_margin = 10
    img_max_w = border_w - 2 * img_margin
    img_max_h = 110  # Increased height for less bottom gap
    img_x = border_x + img_margin
    img_y = border_y + img_margin

    if cover_img and os.path.exists(cover_img):
        cropped_img = crop_to_aspect(cover_img, (int(img_max_w*3), int(img_max_h*3)))
        pdf.image(cropped_img, x=img_x, y=img_y, w=img_max_w, h=img_max_h)
        if cropped_img != cover_img and os.path.exists(cropped_img):
            os.remove(cropped_img)

    # Title and author below image, inside border
    text_y = img_y + img_max_h + 8
    pdf.set_xy(border_x, text_y)
    pdf.set_font('Times', 'B', 18)
    # Use multi_cell for title to wrap long titles, centered
    pdf.multi_cell(border_w, 12, clean_text_for_pdf(title), align='C')
    pdf.ln(8)  # Add vertical space between title and author
    pdf.set_font('Times', 'I', 13)
    pdf.set_x(border_x)  # Ensure X is at the left border
    pdf.multi_cell(border_w, 8, clean_text_for_pdf(f'A story by {author}'.strip()), align='C')

    # Logos and name links below the border, centered and larger
    logo_y = border_y + border_h + 10  # Just below the border
    webis_logo_w, webis_logo_h = 24, 14
    bauhaus_logo_w, bauhaus_logo_h = 32, 14
    spacing = 18
    logos_total_w = webis_logo_w + spacing + bauhaus_logo_w
    logos_x = border_x + (border_w - logos_total_w) / 2

    # After drawing the logos
    # webis logo
    if webis_logo and os.path.exists(webis_logo):
        pdf.image(webis_logo, x=logos_x, y=logo_y, w=webis_logo_w, h=webis_logo_h)
        pdf.set_xy(logos_x, logo_y + webis_logo_h + 2)
        pdf.set_font('Times', '', 11)
        pdf.cell(webis_logo_w, 6, 'webis.de', align='C')

    # bauhaus logo
    if bauhaus_logo and os.path.exists(bauhaus_logo):
        bauhaus_x = logos_x + webis_logo_w + spacing
        pdf.image(bauhaus_logo, x=bauhaus_x, y=logo_y, w=bauhaus_logo_w, h=bauhaus_logo_h)
        pdf.set_xy(bauhaus_x, logo_y + bauhaus_logo_h + 2)
        pdf.set_font('Times', '', 11)
        pdf.cell(bauhaus_logo_w, 6, 'uni-weimar.de', align='C')

    # Story pages: one per scene, alternating image/text layout with perfect wrap
    for i, scene in enumerate(scenes):
        pdf.add_page()
        pdf.set_auto_page_break(auto=False)
        # --- Layout parameters ---
        margin = 25  # Attractive outer margin
        img_w = 90   # Slightly larger image for visual balance
        img_h = 110
        col_gap = 12  # Space between image and text
        text_w = 210 - 2 * margin - img_w - col_gap  # Remaining width for text beside image
        y_start = 38
        font_size = 16  # Increased font size for story pages
        pdf.set_left_margin(margin)
        pdf.set_right_margin(margin)
        pdf.set_font('Times', 'B', 15)
        pdf.set_xy(0, 18)
        # Show just 'Scene1', 'Scene2', etc. at the top of each page
        pdf.cell(0, 10, f"Scene{i+1}", ln=1, align='C')
        pdf.set_font('Times', '', font_size)
        line_height = 10  # Increased line height for readability
        page_w = 210
        full_text_w = page_w - 2 * margin

        # Combine all paragraphs into one single continuous paragraph
        paragraphs = scene.get('paragraphs', [])
        full_text = clean_text_for_pdf(' '.join([re.sub(r'\s+', ' ', p).strip() for p in paragraphs]))
        img = scene.get('image')

        # Determine layout: odd pages image left, even pages image right
        if i % 2 == 0:
            img_x = margin
            text_x = margin + img_w + col_gap
        else:
            img_x = page_w - margin - img_w
            text_x = margin

        # Draw image if exists
        img_drawn = False
        if img and os.path.exists(img):
            cropped_img = crop_to_aspect(img, (int(img_w*3), int(img_h*3)))
            pdf.image(cropped_img, x=img_x, y=y_start, w=img_w, h=img_h)
            # Draw border around the image
            border_pad = 2  # Optional: small padding for the border
            pdf.set_draw_color(0, 0, 0)
            pdf.set_line_width(0.5)
            pdf.rect(img_x - border_pad, y_start - border_pad, img_w + 2*border_pad, img_h + 2*border_pad)
            img_drawn = True
            if cropped_img != img and os.path.exists(cropped_img):
                os.remove(cropped_img)

        # --- Render one continuous paragraph beside and below image, no breaks ---
        pdf.set_xy(text_x, y_start)
        pdf.set_font('Times', '', font_size)
        # Use a dummy FPDF to measure how many lines fit beside the image
        from fpdf import FPDF as DummyFPDF
        dummy = DummyFPDF()
        dummy.add_page()
        dummy.set_font('Times', '', font_size)
        dummy.set_left_margin(0)
        dummy.set_right_margin(0)
        dummy.set_xy(0, 0)
        lines = dummy.multi_cell(text_w, line_height, full_text, align='J', split_only=True)
        max_lines = int(img_h // line_height)
        beside_lines = lines[:max_lines]
        below_lines = lines[max_lines:]
        # Draw text beside image (as one continuous paragraph)
        pdf.set_xy(text_x, y_start)
        beside_text = ' '.join(beside_lines)
        pdf.multi_cell(text_w, line_height, beside_text, align='J')
        pdf.set_x(text_x)
        # Draw overflow text below image (as continuation, no new paragraph)
        if below_lines:
            below_y = y_start + img_h + 8  # Extra space below image
            pdf.set_xy(margin, below_y)
            below_text = ' '.join(below_lines)
            pdf.multi_cell(full_text_w, line_height, below_text, align='J')
            pdf.set_x(margin)

        # Add page number
        pdf.set_y(-15)
        pdf.set_font('Times', '', 10)
        pdf.cell(0, 10, f'{i+1}', align='C')
    return pdf


def parse_generated_story_json(uuid):
    story_dir = os.path.join(GENERATED_STORIES_BASE, uuid)
    story_json_path = os.path.join(story_dir, 'story.json')
    scenes = []
    title = 'Your Story'
    
    if os.path.exists(story_json_path):
        try:
            with open(story_json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            scenes = data.get('scenes', [])
            # Prefer main story title if present
            if 'story_title' in data and data['story_title']:
                title = data['story_title']
            elif scenes and 'title' in scenes[0]:
                title = scenes[0]['title']
            
            # Debug: Print scene information
            print(f"Found {len(scenes)} scenes")
            for i, scene in enumerate(scenes):
                print(f"Scene {i+1}: {scene.get('title', 'No title')}")
                print(f"  Paragraphs: {len(scene.get('paragraphs', []))}")
                if scene.get('paragraphs'):
                    print(f"  First paragraph preview: {scene['paragraphs'][0][:50]}...")
            
            # Normalize image paths for all scenes
            for scene in scenes:
                img_path = scene.get('image')
                if img_path:
                    # Handle Windows and Unix path separators
                    clean_path = img_path.replace('generated_stories\\', '').replace('generated_stories/', '')
                    scene['image'] = os.path.join(GENERATED_STORIES_BASE, clean_path)
                else:
                    scene['image'] = None
                    
        except Exception as e:
            print(f"Error loading story JSON: {e}")
            # Create fallback scenes
            scenes = [
                {
                    'title': 'Scene 1',
                    'paragraphs': ['Scene 1 content will be displayed here.'],
                    'image': None
                },
                {
                    'title': 'Scene 2', 
                    'paragraphs': ['Scene 2 content will be displayed here.'],
                    'image': None
                },
                {
                    'title': 'Scene 3',
                    'paragraphs': ['Scene 3 content will be displayed here.'],
                    'image': None
                }
            ]
    else:
        print(f"Story file not found: {story_json_path}")
        # Create fallback scenes
        scenes = [
            {
                'title': 'Scene 1',
                'paragraphs': ['Scene 1 content will be displayed here.'],
                'image': None
            },
            {
                'title': 'Scene 2', 
                'paragraphs': ['Scene 2 content will be displayed here.'],
                'image': None
            },
            {
                'title': 'Scene 3',
                'paragraphs': ['Scene 3 content will be displayed here.'],
                'image': None
            }
        ]
    
    return title, scenes


def render_page():
    def star_rating(label, explanation):
        col1, col2 = st.columns([2, 4])
        with col1:
            st.markdown(f"<b>{label}</b>", unsafe_allow_html=True)
        with col2:
            st.markdown(f"<span style='font-size:0.95rem;color:#bbb'>{explanation}</span>", unsafe_allow_html=True)
        options = ["⭐", "⭐⭐", "⭐⭐⭐"]
        rating = st.selectbox(
            label=f"{label} rating",
            options=options,
            index=0,
            label_visibility="collapsed"
        )
        st.markdown("<br>", unsafe_allow_html=True)
        return rating

    def content():
        st.markdown("<div style='font-size: 3rem; text-align: center;'>⭐</div>", unsafe_allow_html=True)
        st.image("https://cdn-icons-png.flaticon.com/512/1828/1828884.png", width=64)
        st.markdown("<div class='illumulus-field-heading'>Rate Your Story</div>", unsafe_allow_html=True)
        st.markdown("""
        <div style='font-size:1.1rem; margin-bottom:0.5rem;'><b>Please rate your story on the following aspects:</b><br>
        <span style='font-size:0.98rem;'>1 star = Low, 2 stars = Medium, 3 stars = High</span></div>
        """, unsafe_allow_html=True)
        empathy_rating = star_rating("Empathy", "How much did you feel for the characters?")
        engagement_rating = star_rating("Engagement", "How much did the story keep your attention?")
        surprise_rating = star_rating("Surprise", "How unexpected or original was the story?")
        feedback_text = st.text_area("Share your thoughts...")
        
        with st.container():
            st.markdown('<div class="green-btn">', unsafe_allow_html=True)
            if st.button("Submit Feedback & Print", key="submit_and_print"):
                st.success("Thank you for your feedback! Printing your storybook...")
                
                # Convert star ratings to numbers
                empathy_num = len(empathy_rating) if empathy_rating in ['⭐', '⭐⭐', '⭐⭐⭐'] else 0
                engagement_num = len(engagement_rating) if engagement_rating in ['⭐', '⭐⭐', '⭐⭐⭐'] else 0
                surprise_num = len(surprise_rating) if surprise_rating in ['⭐', '⭐⭐', '⭐⭐⭐'] else 0
                
                # Show user rating summary
                st.markdown(f"""
                <b>Your Ratings:</b><br>
                Empathy: {empathy_rating}{'☆'*(3-empathy_num)}<br>
                Engagement: {engagement_rating}{'☆'*(3-engagement_num)}<br>
                Surprise: {surprise_rating}{'☆'*(3-surprise_num)}<br>
                """, unsafe_allow_html=True)
                
                # Get main story title from generated story JSON
                session_uuid = st.session_state.get('myuuid')
                title, scenes = parse_generated_story_json(session_uuid)
                # Save feedback to CSV with correct story title
                save_feedback(
                    empathy_num,
                    engagement_num,
                    surprise_num,
                    feedback_text,
                    title
                )
                
                # Generate and print PDF
                cover_img = scenes[0]['image'] if scenes and scenes[0]['image'] and os.path.exists(scenes[0]['image']) else None
                user_title = title  # This should be the main story title
                print("Main story title for cover page:", user_title)  # Debug print
                author = 'Illumulus'
                pdf = generate_storybook_pdf(user_title, author, scenes, cover_img, WEBIS_LOGO, BAUHAUS_LOGO)
                # Always overwrite the same file in the components folder
                pdf_path = os.path.join(os.path.dirname(__file__), "storybook.pdf")
                try:
                    pdf.output(pdf_path)
                    printed = False
                    if sys.platform == "win32":
                        try:
                            os.startfile(pdf_path, 'print')
                            st.success("PDF sent to printer successfully!")
                            printed = True
                        except Exception as e:
                            st.error(f"Printing failed: {e}")
                    elif sys.platform.startswith("linux"):
                        try:
                            result = subprocess.run(['lp', pdf_path], capture_output=True, text=True)
                            if result.returncode == 0:
                                st.success("PDF sent to printer successfully!")
                                printed = True
                            else:
                                st.warning("Could not print automatically. Please open and print the PDF manually.")
                        except Exception as e:
                            st.warning(f"Automatic printing failed: {e}. Please open and print the PDF manually.")
                    else:
                        st.warning("Automatic printing is only supported on Windows and Linux. Please open and print the PDF manually.")
                    if not printed:
                        st.markdown(f"[Download your storybook PDF]({pdf_path}) and print it manually.")
                except PermissionError:
                    st.error("Permission denied: Please close 'storybook.pdf' in any viewer or printer before generating a new story.")
                    return
                # Reset and go back to start
                st.session_state.page_idx = 0
                st.session_state.myuuid = str(uuid.uuid4())
                getattr(st, "rerun", st.experimental_rerun)()
            st.markdown('</div>', unsafe_allow_html=True)
    central_box(content)


def save_feedback(emp, eng, surp, comment, story_title):
    feedback_file = "feedback.csv"
    file_exists = os.path.isfile(feedback_file)
    with open(feedback_file, "a", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Story Title", "Empathy", "Engagement", "Surprise", "Comment"])
        writer.writerow([story_title, emp, eng, surp, comment]) 


def create_booklet_pdf(input_pdf_path="storybook.pdf", output_pdf_path="storybook_booklet.pdf"):
    """Rearrange a 4-page PDF into booklet order: [0, 3, 1, 2] for double-sided printing."""
    order = [0, 3, 1, 2]
    if not os.path.exists(input_pdf_path):
        print(f"Error: {input_pdf_path} does not exist. Please generate the PDF first.")
        return False
    reader = PdfReader(input_pdf_path)
    if len(reader.pages) < 4:
        print("Error: PDF must have at least 4 pages for booklet printing.")
        return False
    writer = PdfWriter()
    for i in order:
        writer.add_page(reader.pages[i])
    with open(output_pdf_path, "wb") as f:
        writer.write(f)
    print(f"Booklet PDF saved as {output_pdf_path}")
    return True 