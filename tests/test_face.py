import shutil
import subprocess

import cv2
import pytest

from welvox_surecaps.face import caption_y, detect_face, face_for_video


def test_no_face_keeps_default():
    assert caption_y(None) == 0.64


def test_face_clear_of_caption_keeps_default():
    assert caption_y((0.1, 0.4)) == 0.64


def test_face_over_caption_moves_it_clear():
    # face runs from 0.55 to 0.80, so the default band (0.57 to 0.71) is covered
    top, bottom = 0.55, 0.80
    y = caption_y((top, bottom))
    half = 0.07
    assert y + half <= top or y - half >= bottom
    assert y != 0.64


def test_moves_above_when_below_has_no_room():
    # face sits low on screen, so there is no room below it
    y = caption_y((0.70, 0.93))
    assert y < 0.70


def test_caption_stays_on_screen():
    y = caption_y((0.0, 0.99))
    assert 0.07 <= y <= 0.93


def test_detects_face_in_test_photo(tmp_path):
    try:
        from skimage import data
    except ImportError:
        pytest.skip("scikit-image not installed")
    img = cv2.cvtColor(data.astronaut(), cv2.COLOR_RGB2BGR)
    box = detect_face(img)
    assert box is not None
    x0, y0, x1, y1 = box
    assert 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1


def test_no_face_in_blank_image():
    blank = __import__("numpy").full((480, 360, 3), 60, dtype="uint8")
    assert detect_face(blank) is None


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg not installed")
def test_face_for_video_finds_face_in_still_video(tmp_path):
    try:
        from skimage import data
    except ImportError:
        pytest.skip("scikit-image not installed")
    photo = tmp_path / "face.png"
    cv2.imwrite(str(photo), cv2.cvtColor(data.astronaut(), cv2.COLOR_RGB2BGR))
    video = tmp_path / "face.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(photo), "-t", "2",
                    "-r", "10", "-pix_fmt", "yuv420p", str(video)], check=True)
    result = face_for_video(str(video), samples=2)
    assert result is not None
    top, bottom = result
    assert 0 <= top < bottom <= 1
