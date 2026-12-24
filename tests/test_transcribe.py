import json
from types import SimpleNamespace as NS

import pytest

from welvox_surecaps.transcribe import words_from_segments, transcribe


def seg(*words):
    return NS(words=[NS(word=w, start=s, end=e) for w, s, e in words])


def test_converts_segments_to_word_list():
    segments = [seg((" Hello", 0.2, 0.5), (" world.", 0.5, 1.0)), seg((" Bye", 2.0, 2.3))]
    words = words_from_segments(segments)
    assert words == [
        {"w": "Hello", "s": 0.2, "e": 0.5},
        {"w": "world.", "s": 0.5, "e": 1.0},
        {"w": "Bye", "s": 2.0, "e": 2.3},
    ]


def test_skips_blank_and_backwards_words():
    segments = [seg(("  ", 0, 0.1), ("bad", 3, 2), ("ok", 4, 4.5))]
    assert words_from_segments(segments) == [{"w": "ok", "s": 4.0, "e": 4.5}]


def test_handles_segment_without_words():
    assert words_from_segments([NS(words=None)]) == []


def test_missing_library_gives_clear_message(monkeypatch):
    import builtins
    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "faster_whisper":
            raise ImportError
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    with pytest.raises(SystemExit, match="pip install faster-whisper"):
        transcribe("x.mp4")
