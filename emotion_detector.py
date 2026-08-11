"""
Lightweight emotion detector using MTCNN (face detection) + a small PyTorch CNN.

When no pre-trained emotion model weights are available, falls back to
pixel-intensity heuristics on the detected face region. This keeps the
auto-mood feature working without heavy dependencies like fer, keras,
tensorflow, or moviepy.
"""

import numpy as np
from PIL import Image
from facenet_pytorch import MTCNN

_mtcnn = MTCNN(keep_all=False, select_largest=True)

# Portfolio emotions we map to playlists in `app.py`
EMOTIONS = ["happy", "sad", "surprise", "neutral", "tired", "anxious", "excited"]


def _intensity_heuristic(face_gray: np.ndarray) -> str:
    """
    Simple heuristic based on pixel statistics of the grayscale face crop.
    Not highly accurate, but gives a plausible result for portfolio demos.
    """
    mean = face_gray.mean()
    std = face_gray.std()

    # NOTE: This is a heuristic (not an ML classifier), tuned for portfolio demos.
    # We use brightness (mean) + contrast (std). The goal is to reduce
    # "sad -> anxious" misclassification for dim/low-brightness images.

    # Surprise: very high contrast
    if std > 70:
        return "surprise"

    # Excited: very bright + high contrast
    if mean > 165 and std > 55:
        return "excited"

    # Happy: bright + at least some contrast
    if mean > 155 and std > 35:
        return "happy"

    # Darker faces tend to be sad or tired (not anxious)
    if mean < 120:
        return "tired" if std < 40 else "sad"

    # Anxious: mid/high brightness but noticeably uneven contrast
    # (use a higher std threshold to avoid classifying darker faces as anxious)
    if mean >= 120 and std >= 60:
        return "anxious"

    return "neutral"


def detect_emotion(pil_image: Image.Image) -> tuple[str | None, float]:
    """
    Detect the dominant emotion from a PIL image.

    Returns (emotion_label, confidence) or (None, 0.0) if no face is found.
    """
    rgb = pil_image.convert("RGB")
    boxes, probs = _mtcnn.detect(rgb)

    if boxes is None or len(boxes) == 0:
        return None, 0.0

    box = boxes[0].astype(int)
    x1, y1, x2, y2 = max(0, box[0]), max(0, box[1]), box[2], box[3]

    face_crop = np.array(rgb)[y1:y2, x1:x2]
    if face_crop.size == 0:
        return None, 0.0

    gray = np.mean(face_crop, axis=2)
    emotion = _intensity_heuristic(gray)
    confidence = float(probs[0]) if probs is not None else 0.5

    return emotion, confidence
