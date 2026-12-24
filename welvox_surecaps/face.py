"""Find the speaker's face and keep the captions off it.

Positions are fractions of the frame, from 0 (top or left) to 1 (bottom or right).
Detection uses OpenCV's Haar cascade. It is fast and needs no model download,
but it misses faces that are turned away or very dark, so check the result on your video.
"""
import os
import shutil
import subprocess
import tempfile

import cv2
import numpy as np

CASCADE = os.path.join(os.path.dirname(__file__), "data", "haarcascade_frontalface_default.xml")


def caption_y(face, default=0.64, band=0.14, margin=0.03):
    """Return the caption's centre height (0 to 1) that keeps it off the face.

    `face` is (top, bottom) as fractions, or None when no face was found.
    The caption band is `band` tall. We keep the default position when it is clear
    of the face. Otherwise we move the caption just below the face, or just above it,
    whichever is closer to the default and still on screen.
    """
    if face is None:
        return default
    top, bottom = face
    half = band / 2
    low, high = half, 1 - half

    def clear(c):
        return c + half <= top - margin or c - half >= bottom + margin

    if clear(default):
        return default

    candidates = []
    below = bottom + margin + half
    above = top - margin - half
    if low <= below <= high:
        candidates.append(below)
    if low <= above <= high:
        candidates.append(above)
    if not candidates:
        return default
    return min(candidates, key=lambda c: abs(c - default))


def detect_face(bgr_image):
    """Return the largest face as (x0, y0, x1, y1) fractions, or None."""
    h, w = bgr_image.shape[:2]
    gray = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2GRAY)
    cascade = cv2.CascadeClassifier(CASCADE)
    faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5,
                                     minSize=(int(w * 0.12), int(w * 0.12)))
    if len(faces) == 0:
        return None
    x, y, fw, fh = max(faces, key=lambda f: f[2] * f[3])
    return x / w, y / h, (x + fw) / w, (y + fh) / h


def face_for_video(video, samples=5):
    """Check a few frames spread through the video and return the typical face position.

    Returns (top, bottom) as fractions, or None if no face was found in any frame.
    """
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        raise SystemExit("ffmpeg and ffprobe are needed for face detection.")

    duration = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
        capture_output=True, text=True, check=True).stdout.strip())

    boxes = []
    with tempfile.TemporaryDirectory() as tmp:
        for i in range(samples):
            t = duration * (i + 0.5) / samples
            frame = os.path.join(tmp, f"f{i}.png")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", video,
                            "-frames:v", "1", frame], check=True)
            image = cv2.imread(frame)
            if image is None:
                continue
            box = detect_face(image)
            if box:
                boxes.append(box)

    if not boxes:
        return None
    tops = np.median([b[1] for b in boxes])
    bottoms = np.median([b[3] for b in boxes])
    return float(tops), float(bottoms)
