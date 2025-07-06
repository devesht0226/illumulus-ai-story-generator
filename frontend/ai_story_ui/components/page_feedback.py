import streamlit as st
from .layout import central_box
from fpdf import FPDF
from PIL import Image, ImageOps
import os
import re
import time
import uuid
import csv

# Paths to logos
WEBIS_LOGO = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../webis logo.png'))
BAUHAUS_LOGO = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../Bauhaus-Universität Weimar logo.png'))
# Path to story markdown
STORY_MD = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../only_agents/final_story_with_images.md'))
# Base path for story images
STORY_IMG_BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../only_agents/'))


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
    # Replace en dash, em dash, smart quotes, and other common unicode with ASCII
    replacements = {
        '\u2013': '-',  # en dash
        '\u2014': '-',  # em dash
        '\u2018': "'",  # left single quote
        '\u2019': "'",  # right single quote
        '\u201c': '"',  # left double quote
        '\u201d': '"',  # right double quote
        '\u2026': '...',  # ellipsis
    }
    for uni, ascii_char in replacements.items():
        text = text.replace(uni, ascii_char)
    # Remove any other non-latin-1 characters
    return text.encode('latin-1', 'replace').decode('latin-1')


def crop_to_aspect(img_path, target_size):
    try:
        img = Image.open(img_path)
        img = ImageOps.fit(img, target_size, Image.ANTIALIAS)
        temp_path = img_path + "_cropped_temp.jpg"
        img.save(temp_path)
        return temp_path
    except Exception:
        return img_path


def generate_storybook_pdf(title, author, paragraphs, images, cover_img, webis_logo, bauhaus_logo):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=18)
    # Cover page
    pdf.add_page()
    border_x = 25
    border_y = 25
    border_w = 160
    border_h = 160
    pdf.set_draw_color(0, 0, 0)
    pdf.set_line_width(0.5)
    pdf.rect(border_x, border_y, border_w, border_h)
    # Image inside border (cropped)
    if cover_img and os.path.exists(cover_img):
        img_w, img_h = 110, 70
        img_x = border_x + (border_w - img_w) / 2
        img_y = border_y + 5
        cropped_img = crop_to_aspect(cover_img, (int(img_w*3), int(img_h*3)))
        pdf.image(cropped_img, x=img_x, y=img_y, w=img_w, h=img_h)
        if cropped_img != cover_img and os.path.exists(cropped_img):
            os.remove(cropped_img)
    # Title and subtitle inside border
    pdf.set_xy(border_x, border_y + 85)
    pdf.set_font('Times', 'B', 16)
    pdf.cell(border_w, 12, clean_text_for_pdf(title), ln=2, align='C')
    pdf.set_font('Times', 'I', 12)
    pdf.cell(border_w, 8, clean_text_for_pdf(f'A story by {author}'), ln=2, align='C')
    # Centered logos and text at the bottom
    webis_text = 'webis.de'
    uni_text = 'uni-weimar.de'
    webis_logo_w, webis_logo_h = 10, 10
    bauhaus_logo_w, bauhaus_logo_h = 18, 10
    spacing = 4
    pdf.set_font('Times', '', 10)
    webis_text_w = pdf.get_string_width(webis_text)
    uni_text_w = pdf.get_string_width(uni_text)
    total_w = webis_text_w + spacing + webis_logo_w + spacing*2 + uni_text_w + spacing + bauhaus_logo_w
    x_start = (210 - total_w) / 2
    y_pos = 200
    pdf.set_xy(x_start, y_pos + 2)
    pdf.cell(webis_text_w, 5, webis_text, align='L')
    if webis_logo and os.path.exists(webis_logo):
        pdf.image(webis_logo, x=x_start + webis_text_w + spacing, y=y_pos, w=webis_logo_w, h=webis_logo_h)
    pdf.set_xy(x_start + webis_text_w + spacing + webis_logo_w + spacing, y_pos + 2)
    pdf.cell(uni_text_w, 5, uni_text, align='L')
    if bauhaus_logo and os.path.exists(bauhaus_logo):
        pdf.image(bauhaus_logo, x=x_start + webis_text_w + spacing + webis_logo_w + spacing + uni_text_w + spacing, y=y_pos, w=bauhaus_logo_w, h=bauhaus_logo_h)
    # Story pages with alternating layouts
    for i, (para, img) in enumerate(zip(paragraphs, images)):
        pdf.add_page()
        pdf.set_auto_page_break(auto=False)
        pdf.set_left_margin(25)
        pdf.set_right_margin(25)
        pdf.set_font('Times', 'B', 14)
        pdf.set_xy(0, 18)
        pdf.cell(0, 10, clean_text_for_pdf(title), ln=1, align='C')
        pdf.set_font('Times', '', 12)
        if i % 3 == 0:
            col_y = 35
            col_w = 80
            text_x = 25
            img_x = 115
            pdf.set_xy(text_x, col_y)
            pdf.multi_cell(col_w, 5, clean_text_for_pdf(para), align='J')
            if img and os.path.exists(img):
                cropped_img = crop_to_aspect(img, (180, 120))
                pdf.set_xy(img_x, col_y)
                pdf.set_draw_color(0, 0, 0)
                pdf.set_line_width(0.3)
                pdf.rect(img_x - 2, col_y - 2, 60 + 4, 40 + 4)
                pdf.image(cropped_img, x=img_x, y=col_y, w=60, h=40)
                if cropped_img != img and os.path.exists(cropped_img):
                    os.remove(cropped_img)
        elif i % 3 == 1:
            col_y = 35
            col_w = 80
            img_x = 25
            text_x = 115
            if img and os.path.exists(img):
                cropped_img = crop_to_aspect(img, (180, 120))
                pdf.set_xy(img_x, col_y)
                pdf.set_draw_color(0, 0, 0)
                pdf.set_line_width(0.3)
                pdf.rect(img_x - 2, col_y - 2, 60 + 4, 40 + 4)
                pdf.image(cropped_img, x=img_x, y=col_y, w=60, h=40)
                if cropped_img != img and os.path.exists(cropped_img):
                    os.remove(cropped_img)
            pdf.set_xy(text_x, col_y)
            pdf.multi_cell(col_w, 5, clean_text_for_pdf(para), align='J')
        else:
            img_w = 70
            img_h = 40
            img_x = (210 - img_w) / 2
            img_y = 30
            if img and os.path.exists(img):
                cropped_img = crop_to_aspect(img, (210, 120))
                pdf.set_draw_color(0, 0, 0)
                pdf.set_line_width(0.3)
                pdf.rect(img_x - 2, img_y - 2, img_w + 4, img_h + 4)
                pdf.image(cropped_img, x=img_x, y=img_y, w=img_w, h=img_h)
                if cropped_img != img and os.path.exists(cropped_img):
                    os.remove(cropped_img)
                text_y = img_y + img_h + 8
            else:
                text_y = 40
            pdf.set_xy(25, text_y)
            pdf.multi_cell(160, 5, clean_text_for_pdf(para), align='J')
        pdf.set_y(-15)
        pdf.set_font('Times', '', 10)
        pdf.cell(0, 10, f'{i+1}', align='C')
    return pdf


def render_page():
    def star_rating(label, explanation, key):
        col1, col2 = st.columns([2, 4])
        with col1:
            st.markdown(f"<b>{label}</b>", unsafe_allow_html=True)
        with col2:
            st.markdown(f"<span style='font-size:0.95rem;color:#bbb'>{explanation}</span>", unsafe_allow_html=True)
        options = ["⭐", "⭐⭐", "⭐⭐⭐"]
        current_value = st.session_state.get(key, 0)
        if isinstance(current_value, int) and 1 <= current_value <= 3:
            index = current_value - 1
        elif isinstance(current_value, str) and current_value in options:
            index = options.index(current_value)
        else:
            index = 0
        rating = st.selectbox(
            label=f"{label} rating",
            options=options,
            index=index,
            key=key + '_select',
            label_visibility="collapsed"
        )
        st.session_state[key] = options.index(rating) + 1 if rating in options else 0
        st.markdown("<br>", unsafe_allow_html=True)

    def content():
        st.markdown("<div style='font-size: 3rem; text-align: center;'>⭐</div>", unsafe_allow_html=True)
        st.image("https://cdn-icons-png.flaticon.com/512/1828/1828884.png", width=64)
        st.markdown("<div class='illumulus-field-heading'>Rate Your Story</div>", unsafe_allow_html=True)
        st.markdown("""
        <div style='font-size:1.1rem; margin-bottom:0.5rem;'><b>Please rate your story on the following aspects:</b><br>
        <span style='font-size:0.98rem;'>1 star = Low, 2 stars = Medium, 3 stars = High</span></div>
        """, unsafe_allow_html=True)
        star_rating("Empathy", "How much did you feel for the characters?", "rate_empathy")
        star_rating("Engagement", "How much did the story keep your attention?", "rate_engagement")
        star_rating("Surprise", "How unexpected or original was the story?", "rate_surprise")
        st.text_area("Share your thoughts...", key="feedback_text")
        with st.container():
            st.markdown('<div class="green-btn">', unsafe_allow_html=True)
            if st.button("Submit Feedback & Print", key="submit_and_print"):
                st.success("Thank you for your feedback! Printing your storybook...")
                # Show user rating summary
                st.markdown(f"""
                <b>Your Ratings:</b><br>
                Empathy: {'⭐'*st.session_state.get('rate_empathy',0)}{'☆'*(3-st.session_state.get('rate_empathy',0))}<br>
                Engagement: {'⭐'*st.session_state.get('rate_engagement',0)}{'☆'*(3-st.session_state.get('rate_engagement',0))}<br>
                Surprise: {'⭐'*st.session_state.get('rate_surprise',0)}{'☆'*(3-st.session_state.get('rate_surprise',0))}<br>
                """, unsafe_allow_html=True)
                # Save feedback to CSV
                save_feedback(
                    st.session_state.get('rate_empathy', 0),
                    st.session_state.get('rate_engagement', 0),
                    st.session_state.get('rate_surprise', 0),
                    st.session_state.get('feedback_text', ''),
                    st.session_state.get('story_idea', 'Your Story')
                )
                time.sleep(3)
                paragraphs, images = parse_story_md(STORY_MD)
                cover_img = images[0] if images and images[0] and os.path.exists(images[0]) else None
                title = st.session_state.get('story_idea', 'Your Story')
                author = 'Illumulus'
                pdf = generate_storybook_pdf(title, author, paragraphs, images, cover_img, WEBIS_LOGO, BAUHAUS_LOGO)
                pdf_path = os.path.join(os.path.dirname(__file__), 'storybook.pdf')
                pdf.output(pdf_path)
                try:
                    os.startfile(pdf_path, 'print')
                except Exception as e:
                    st.error(f"Direct print failed: {e}")
                # Reset the session for a new story
                st.session_state.page_idx = 0
                st.session_state.myuuid = str(uuid.uuid4())
                st.rerun()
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