import json
import os
import shutil
import subprocess

import pytest

from welvox_surecaps.ass import write_ass
from welvox_surecaps.fit import DoesNotFit, fit
from welvox_surecaps.render import render
from welvox_surecaps.words import Word, Caption, group, load_words

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
needs_ffmpeg = pytest.mark.skipif(
    shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
    reason="ffmpeg not installed",
)


def write_json(tmp_path, data, name="words.json"):
    p = tmp_path / name
    p.write_text(json.dumps(data), encoding="utf-8")
    return str(p)


# ---------- fit.py ----------

def test_short_line_keeps_full_size():
    size, lines = fit("Hello there", FONT, 900)
    assert size == 90
    assert lines == ["Hello there"]


def test_long_line_wraps_into_even_lines():
    size, lines = fit("Seven free caption styles", FONT, 900)
    assert len(lines) == 2
    assert " ".join(lines) == "Seven free caption styles"


def test_fit_keeps_every_word_in_order():
    text = "Internationalization infrastructure responsibilities"
    _, lines = fit(text, FONT, 900)
    assert " ".join(lines) == text


def test_empty_text_returns_no_lines():
    assert fit("", FONT, 900) == (90, [])


def test_unbreakable_word_raises():
    with pytest.raises(DoesNotFit):
        fit("x" * 80, FONT, 900)


# ---------- words.py ----------

def test_load_words_sorts_and_skips_blanks(tmp_path):
    path = write_json(tmp_path, [
        {"w": "second", "s": 1.0, "e": 1.4},
        {"w": "  ", "s": 0.5, "e": 0.6},
        {"w": "first", "s": 0.1, "e": 0.4},
    ])
    words = load_words(path)
    assert [w.text for w in words] == ["first", "second"]


def test_load_words_rejects_missing_fields(tmp_path):
    path = write_json(tmp_path, [{"w": "hi", "s": 0.1}])
    with pytest.raises(ValueError, match="needs"):
        load_words(path)


def test_load_words_rejects_backwards_timing(tmp_path):
    path = write_json(tmp_path, [{"w": "a", "s": 2, "e": 1}])
    with pytest.raises(ValueError, match="ends before"):
        load_words(path)


def test_group_breaks_at_punctuation():
    words = [Word("Hi.", 0, 0.3), Word("Bye", 0.35, 0.6)]
    captions = group(words)
    assert [c.text for c in captions] == ["Hi.", "Bye"]


def test_group_breaks_at_long_pause():
    words = [Word("one", 0, 0.3), Word("two", 1.0, 1.3)]
    assert len(group(words)) == 2


def test_group_limits_word_count():
    words = [Word(f"w{i}", i * 0.2, i * 0.2 + 0.15) for i in range(9)]
    captions = group(words, max_words=4)
    assert all(len(c.words) <= 4 for c in captions)
    assert sum(len(c.words) for c in captions) == 9


def test_caption_timing_comes_from_its_words():
    c = Caption([Word("a", 1.0, 1.2), Word("b", 1.3, 1.8)])
    assert (c.start, c.end) == (1.0, 1.8)


# ---------- ass.py ----------

def test_ass_file_has_one_line_per_caption(tmp_path):
    captions = group([Word("Hello", 0.2, 0.6), Word("world.", 0.6, 1.0), Word("Bye", 2.0, 2.4)])
    out = tmp_path / "c.ass"
    write_ass(captions, str(out), FONT)
    dialogue = [l for l in out.read_text(encoding="utf-8").splitlines() if l.startswith("Dialogue:")]
    assert len(dialogue) == len(captions) == 2


def test_ass_escapes_curly_braces(tmp_path):
    captions = group([Word("{evil}", 0, 0.5)])
    out = tmp_path / "c.ass"
    write_ass(captions, str(out), FONT)
    line = [l for l in out.read_text(encoding="utf-8").splitlines() if l.startswith("Dialogue:")][0]
    assert "{evil}" not in line
    assert "(evil)" in line


def test_ass_time_format(tmp_path):
    captions = group([Word("Hi", 3661.5, 3662.25)])
    out = tmp_path / "c.ass"
    write_ass(captions, str(out), FONT)
    assert "1:01:01.50,1:01:02.25" in out.read_text(encoding="utf-8")


# ---------- render.py ----------

@needs_ffmpeg
def test_render_makes_a_video_with_captions(tmp_path):
    src = tmp_path / "in.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=0x333333:s=360x640:r=30:d=3",
         "-f", "lavfi", "-i", "sine=d=3", "-shortest", "-pix_fmt", "yuv420p", str(src)],
        check=True,
    )
    words = write_json(tmp_path, [{"w": "Hello", "s": 0.2, "e": 0.8}, {"w": "there", "s": 0.9, "e": 1.5}])
    out = tmp_path / "out.mp4"
    _, count = render(str(src), words, str(out), font=FONT)
    assert out.exists() and out.stat().st_size > 0
    assert count == 1


def test_render_rejects_empty_word_list(tmp_path):
    words = write_json(tmp_path, [])
    if shutil.which("ffmpeg") is None:
        pytest.skip("ffmpeg not installed")
    with pytest.raises(SystemExit, match="No words"):
        render("does-not-matter.mp4", words, str(tmp_path / "o.mp4"), font=FONT)
