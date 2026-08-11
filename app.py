import streamlit as st
import base64
import os
import numpy as np
from PIL import Image

# --- Page config ---
img = Image.open('./images/si.png')
st.set_page_config(
    page_title="Mood Based Music Recommendation",
    page_icon=img,
    layout="centered",
)

# --- Background ---
def add_bg_from_local(image_file):
    with open(image_file, "rb") as f:
        encoded_string = base64.b64encode(f.read())
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: linear-gradient(rgba(0,0,0,0.45), rgba(0,0,0,0.45)),
                url(data:image/png;base64,{encoded_string.decode()});
            background-size: cover;
            background-attachment: fixed;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

add_bg_from_local('./images/songs.jpg')

# --- Global styles ---
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Poppins', sans-serif;
    }

    .emotion-card {
        padding: 1.2rem 1.5rem;
        border-radius: 12px;
        margin: 0.8rem 0;
        color: #fff;
        font-size: 1.1rem;
        font-weight: 600;
        text-align: center;
    }

    .main-title {
        text-align: center;
        font-size: 2.4rem;
        font-weight: 700;
        color: #fff;
        text-shadow: 2px 2px 8px rgba(0,0,0,0.5);
        margin-bottom: 0.2rem;
    }

    .sub-title {
        text-align: center;
        font-size: 1.1rem;
        color: #e0e0e0;
        text-shadow: 1px 1px 4px rgba(0,0,0,0.4);
        margin-bottom: 1.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Emotion config: color + message + playlist ---
EMOTION_CONFIG = {
    'happy': {
        'color': '#f59e0b',
        'emoji': '😊',
        'message': "You're happy! Here are some feel-good tracks.",
        'playlist_id': '37i9dQZF1EIgG2NEOhqsD7',
    },
    'sad': {
        'color': '#6366f1',
        'emoji': '😢',
        'message': "Feeling down? These songs understand you.",
        'playlist_id': '37i9dQZF1DX7qK8ma5wgG1',
    },
    'neutral': {
        'color': '#8b5cf6',
        'emoji': '😐',
        'message': "Feeling chill? Here are some relaxing picks.",
        'playlist_id': '37i9dQZF1DX4WYpdgoIcn6',
    },
    'surprise': {
        'color': '#ec4899',
        'emoji': '😲',
        'message': "Surprised! Here's some energetic music to match.",
        'playlist_id': '37i9dQZF1DX70RN3TfWWJh',
    },
    'tired': {
        'color': '#64748b',
        'emoji': '😴',
        'message': "Feeling tired? Rest up with these calm tracks.",
        'playlist_id': '37i9dQZF1DX4WYpdgoIcn6',
    },
    'anxious': {
        'color': '#0ea5e9',
        'emoji': '😰',
        'message': "Feeling anxious? These soothing picks will help.",
        'playlist_id': '37i9dQZF1DX4WYpdgoIcn6',
    },
    'excited': {
        'color': '#ef4444',
        'emoji': '🤩',
        'message': "Excited!! Here's some high-energy music!",
        'playlist_id': '37i9dQZF1DX70RN3TfWWJh',
    },
}

EMOTION_NAMES = list(EMOTION_CONFIG.keys())

# --- Emotion detector import ---
try:
    from emotion_detector import detect_emotion
    _has_emotion_detector = True
except Exception:
    _has_emotion_detector = False

# --- Header ---
st.markdown(
    '<div class="main-title">Mood Based Music Recommendation</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="sub-title">Music recommendations based on your emotion</div>',
    unsafe_allow_html=True,
)

# --- Mode selection ---
option1 = None
mode = st.radio("Choose a mode", ['Mood Selector', 'Auto Mood (upload face)'], horizontal=True)

# --- Mood Selector ---
if mode == 'Mood Selector':
    selected = st.selectbox('How are you feeling?', ['select'] + EMOTION_NAMES)
    if selected != 'select':
        option1 = selected

# --- Auto Mood ---
elif mode == 'Auto Mood (upload face)':
    if not _has_emotion_detector:
        st.warning(
            "Auto mood needs `torch` and `facenet-pytorch`. "
            "Run: `pip install -r requirements.txt`"
        )
    else:
        uploaded_file = st.file_uploader(
            "Upload an image of your face (JPG/PNG)",
            type=["jpg", "jpeg", "png"],
        )

        if uploaded_file is not None:
            os.makedirs("./images", exist_ok=True)
            pil_img = Image.open(uploaded_file).convert("RGB")
            pil_img.save("./images/photo.png")

            col1, col2 = st.columns([1, 2])
            with col1:
                st.image(pil_img, caption="Your photo", use_container_width=True)

            with col2:
                dominant_emotion, confidence = detect_emotion(pil_img)
                if dominant_emotion is None:
                    st.error("No face detected. Try another photo.")
                else:
                    detected = dominant_emotion if dominant_emotion in EMOTION_NAMES else 'neutral'
                    cfg = EMOTION_CONFIG[detected]
                    st.markdown(
                        f'<div class="emotion-card" style="background:{cfg["color"]}">'
                        f'{cfg["emoji"]} Detected: <b>{detected}</b></div>',
                        unsafe_allow_html=True,
                    )
                    option1 = st.radio(
                        "Confirm or change emotion",
                        EMOTION_NAMES,
                        index=EMOTION_NAMES.index(detected),
                        horizontal=True,
                    )

# --- Show playlist ---
if option1 and option1 in EMOTION_CONFIG:
    cfg = EMOTION_CONFIG[option1]
    st.markdown("---")
    st.markdown(
        f'<div class="emotion-card" style="background:{cfg["color"]}">'
        f'{cfg["emoji"]} {cfg["message"]}</div>',
        unsafe_allow_html=True,
    )

    playlist_id = cfg['playlist_id']
    playlist_url = f"https://open.spotify.com/playlist/{playlist_id}"
    st.markdown(f"[Open this playlist in Spotify]({playlist_url})")

    st.markdown(
        f'<iframe src="https://open.spotify.com/embed/playlist/{playlist_id}" '
        f'width="100%" height="352" frameborder="0" style="border-radius:12px" '
        f'allowtransparency="true" '
        f'allow="encrypted-media; autoplay; clipboard-write; fullscreen; picture-in-picture">'
        f'</iframe>',
        unsafe_allow_html=True,
    )
else:
    if option1 is None:
        st.info("Select an emotion to get music recommendations.")
