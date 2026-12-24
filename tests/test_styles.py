import json

import pytest

from welvox_surecaps.ass import write_ass, STYLES
from welvox_surecaps.words import Word, group, load_words

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def dialogue(path):
    return [l for l in path.read_text(encoding="utf-8").splitlines() if l.startswith("Dialogue:")][0]


def test_key_flag_is_read(tmp_path):
    p = tmp_path / "w.json"
    p.write_text(json.dumps([{"w": "big", "s": 0, "e": 0.5, "k": True},
                             {"w": "small", "s": 0.5, "e": 1.0}]))
    words = load_words(str(p))
    assert [w.key for w in words] == [True, False]


def test_key_words_get_highlight_colour(tmp_path):
    captions = group([Word("plain", 0, 0.5), Word("KEY", 0.5, 1.0, True)])
    out = tmp_path / "c.ass"
    write_ass(captions, str(out), FONT)
    line = dialogue(out)
    assert "{\\c&H003FD2FF&}KEY{\\c}" in line
    assert "plain" in line and "{\\c&H003FD2FF&}plain" not in line


def test_wrapped_key_words_stay_on_their_words(tmp_path):
    words = [Word("Internationalization", 0, 0.5), Word("infrastructure", 0.5, 1.0, True),
             Word("responsibilities", 1.0, 1.5)]
    out = tmp_path / "c.ass"
    write_ass(group(words), str(out), FONT)
    text = "\n".join(l for l in out.read_text(encoding="utf-8").splitlines() if l.startswith("Dialogue:"))
    assert text.count("{\\c&H003FD2FF&}") == 1
    assert "{\\c&H003FD2FF&}infrastructure{\\c}" in text


@pytest.mark.parametrize("style", list(STYLES))
def test_each_style_writes_a_file(tmp_path, style):
    out = tmp_path / "c.ass"
    write_ass(group([Word("Hi", 0, 0.5)]), str(out), FONT, style=style)
    text = out.read_text(encoding="utf-8")
    assert "Style: Default," in text


def test_unknown_style_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="unknown style"):
        write_ass(group([Word("Hi", 0, 0.5)]), str(tmp_path / "c.ass"), FONT, style="neon")
