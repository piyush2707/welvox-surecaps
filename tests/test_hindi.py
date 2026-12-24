import json
import os
import tempfile

import pytest

from welvox_surecaps.fit import fit
from welvox_surecaps.words import group, load_words

HINDI_FONT = os.path.join(os.path.dirname(__file__), "fixtures", "NotoSansDevanagari-Bold.ttf")
needs_font = pytest.mark.skipif(not os.path.isfile(HINDI_FONT), reason="Devanagari test font missing")


@needs_font
def test_hindi_line_fits_and_keeps_all_words():
    text = "मैं आज एक वीडियो बना रहा हूँ।"
    size, lines = fit(text, HINDI_FONT, 907)
    assert " ".join(lines) == text
    assert all(l for l in lines)


@needs_font
def test_hindi_splits_at_danda():
    words = [{"w": "नमस्ते।", "s": 0, "e": 0.5}, {"w": "आप", "s": 0.55, "e": 0.8}]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False)
    captions = group(load_words(f.name))
    assert [c.text for c in captions] == ["नमस्ते।", "आप"]
