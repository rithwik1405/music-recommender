# Mood Based Music Recommendation

Mood Based Music Recommendation is a **Streamlit** web app that recommends **Spotify playlists** based on mood.

You can use it in two ways:

1. **Mood Selector (manual)**: choose how you feel (e.g. `happy`, `sad`, `tired`, `anxious`, `excited`).
2. **Auto Mood (demo)**: upload a face image and the app detects a mood, then recommends a matching playlist.

For both modes, the app embeds the corresponding **Spotify playlist** using the public Spotify “embed” URL.

## How the recommendation works

The app maps an emotion label to a fixed Spotify `playlist_id` and shows:
- a clickable link to the playlist
- an embedded Spotify player (iframe)

## Setup

### 1) Use Python 3.10 (recommended)
This project is older and is most reliable on Python 3.10.

If you use `pyenv`:
```bash
pyenv install 3.10.14
pyenv local 3.10.14
```

### 2) Create a virtual environment
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

### 3) Install dependencies
```bash
pip install -r requirements.txt
```

## Run

```bash
streamlit run app.py
```

## Notes
- `images/photo.png` is generated at runtime (from the uploaded image) and is ignored by `.gitignore`.
- The older webcam flow exists in `test.py`, but the UI uses image upload for better reliability on typical systems.
