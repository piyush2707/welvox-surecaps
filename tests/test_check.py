import pytest

from welvox_surecaps.check import check_captions
from welvox_surecaps.fit import fit
from welvox_surecaps.words import Word, Caption, group

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def cap(text, start, end):
    return Caption([Word(text, start, end)])


def test_good_captions_pass():
    captions = group([Word("Hello", 0, 0.8), Word("there.", 0.9, 1.6)])
    assert check_captions(captions, FONT) == []


def test_missing_font_is_reported():
    problems = check_captions([cap("Hi", 0, 1)], "/no/such/font.ttf")
    assert any("font file not found" in p for p in problems)


def test_too_short_caption_is_flagged():
    problems = check_captions([cap("Hi", 0, 0.1)], FONT)
    assert any("only 0.10s" in p for p in problems)


def test_too_long_caption_is_flagged():
    problems = check_captions([cap("Hi", 0, 9)], FONT)
    assert any("stays on screen" in p for p in problems)


def test_overlapping_captions_are_flagged():
    problems = check_captions([cap("one", 0, 1.0), cap("two", 0.5, 1.5)], FONT)
    assert any("starts before the previous caption ends" in p for p in problems)


def test_unbreakable_word_is_flagged():
    problems = check_captions([cap("x" * 80, 0, 1)], FONT)
    assert any("cannot fit" in p for p in problems)


def test_heavy_shrinking_is_flagged():
    text = "Internationalization infrastructure responsibilities extraordinary"
    problems = check_captions([cap(text, 0, 2)], FONT)
    assert any("had to shrink" in p or "cannot fit" in p for p in problems)
