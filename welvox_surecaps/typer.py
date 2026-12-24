"""The "typer" caption look: typewriter letters, typed in step with the speech.

Letters appear one by one across each word's time on screen, with a blinking block cursor
after the last letter. Key words are yellow. Draws one transparent frame at a time.
"""
from PIL import Image, ImageDraw, ImageFont

WHITE = (255, 255, 255)
KEY_YELLOW = (255, 210, 63)
BLINK = 0.5   # seconds for one on/off cycle of the cursor


def _typed_chars(caption, t):
    """Return (text, is_key) pieces that should be visible at time t, across the caption."""
    shown = []
    for word in caption.words:
        if t < word.start:
            break
        n = len(word.text)
        span = max(0.05, min(0.35, (word.end - word.start) * 0.85))
        per = span / max(1, n)
        count = min(n, int((t - word.start) / per) + 1)
        shown.append((word.text[:count], word.key))
        if count < n:
            break
        if count == n:
            shown.append((" ", False))
    return shown


def draw_typer_frame(caption, t, width, height, font_path, y=0.64, number=1, total=1):
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    if t < caption.start:
        return img

    size = int(width * (0.075 if len(caption.text) <= 18 else 0.062))
    max_width = width * 0.84
    # the typer keeps one line, so shrink the text until the whole caption fits
    while True:
        font = ImageFont.truetype(font_path, size)
        if font.getlength(caption.text) <= max_width or size <= 30:
            break
        size -= 2
    draw = ImageDraw.Draw(img)

    pieces = _typed_chars(caption, t)
    base_y = int(height * y)
    x = (width - font.getlength(caption.text)) / 2

    cursor_x = x
    for text, key in pieces:
        colour = KEY_YELLOW if key else WHITE
        draw.text((x + 2, base_y + 3), text, font=font, fill=(0, 0, 0, 200), anchor="lm")
        draw.text((x, base_y), text, font=font, fill=colour + (255,), anchor="lm")
        cursor_x = x + font.getlength(text)
        x += font.getlength(text)

    last_done = t >= caption.end
    if not last_done and (int(t / BLINK) % 2 == 0):
        cw = int(size * 0.5)
        ch = int(size * 0.9)
        draw.rectangle([cursor_x + 4, base_y - ch // 2, cursor_x + 4 + cw, base_y + ch // 2],
                       fill=WHITE + (255,))
    return img
