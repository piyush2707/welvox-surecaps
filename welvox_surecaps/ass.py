"""Write captions as an ASS subtitle file.

FFmpeg reads ASS files and burns them into the video (it uses libass).
Each caption becomes one line on screen, centred at the height you choose.
Text that is too wide gets wrapped and shrunk using fit().
"""
from welvox_surecaps.fit import fit

HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font},{size},&H00FFFFFF,&H000000FF,&H00000000,{back},{bold},0,0,0,100,100,0,0,{border},{outline},{shadow},5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

# Each style is a set of ASS settings. Colours are &HAABBGGRR.
STYLES = {
    # white text with a dark outline
    "plain": {"outline": 3, "shadow": 1, "border": 1, "box": "&H00000000", "bold": -1},
    # text on a solid dark box
    "boxed": {"outline": 14, "shadow": 0, "border": 3, "box": "&HCC000000", "bold": -1},
}

HIGHLIGHT = "&H003FD2FF&"   # key words, yellow (#ffd23f)


def _time(seconds):
    cs = round(seconds * 100)
    h, rem = divmod(cs, 360000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _clean(text):
    # braces start ASS override tags, so swap them out
    return text.replace("{", "(").replace("}", ")")


def _colour_rows(words, rows):
    """Put the wrapped rows back together, colouring key words.

    fit() keeps the words in order, so each row takes the next few words.
    """
    out, i = [], 0
    for row in rows:
        parts = []
        for _ in row.split():
            w = words[i]
            i += 1
            text = _clean(w.text)
            parts.append(r"{\c" + HIGHLIGHT + "}" + text + r"{\c}" if w.key else text)
        out.append(" ".join(parts))
    return out


def write_ass(captions, path, font_path, font_name="DejaVu Sans",
              width=1080, height=1920, y=0.64, max_size=90, min_size=48,
              style="plain"):
    """Write captions to `path`. `y` is the caption height as a fraction of the frame."""
    if style not in STYLES:
        raise ValueError(f"unknown style {style!r}, choose from {', '.join(STYLES)}")
    look = STYLES[style]

    max_width = width * 0.84
    x_pos = width // 2
    y_pos = round(height * y)

    header = HEADER.format(w=width, h=height, font=font_name, size=max_size,
                           outline=look["outline"], shadow=look["shadow"],
                           back=look["box"], bold=look["bold"], border=look["border"])
    lines = [header]

    for caption in captions:
        size, rows = fit(_clean(caption.text), font_path, max_width,
                         size=max_size, min_size=min_size)
        text = r"\N".join(_colour_rows(caption.words, rows))
        lines.append(
            f"Dialogue: 0,{_time(caption.start)},{_time(caption.end)},Default,,0,0,0,,"
            f"{{\\an5\\pos({x_pos},{y_pos})\\fs{size}}}{text}\n"
        )

    with open(path, "w", encoding="utf-8") as f:
        f.writelines(lines)
