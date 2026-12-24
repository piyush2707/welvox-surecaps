"""The "editorial" caption look: magazine serif text.

The key word sits on a deep red paper strip that wipes in from the left when it is spoken.
A small page number sits above the line. Other words fade in at their spoken time.
Draws one transparent frame at a time, like pop.py.
"""
from PIL import Image, ImageDraw, ImageFont

PAPER_RED = (194, 65, 45)
CREAM = (246, 239, 230)
PAGE_NUMBER = (243, 217, 198)


def _wipe(p):
    """0 to 1 with an ease-out, so the strip slows down as it finishes."""
    return 1 - (1 - p) ** 3


def draw_editorial_frame(caption, t, width, height, font_path, y=0.64, wipe_time=0.32, number=1, total=1):
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    visible = [w for w in caption.words if t >= w.start]
    if not visible:
        return img

    txt = caption.text
    size = int(width * (0.11 if len(txt) <= 18 else 0.095))
    font = ImageFont.truetype(font_path, size)
    small = ImageFont.truetype(font_path, max(14, int(size * 0.28)))
    pad_x = int(size * 0.14)
    max_width = width * 0.84

    # wrap into rows, keeping the words' order
    rows, row, row_w = [], [], 0
    for i, w in enumerate(caption.words):
        ww = font.getlength(w.text) + (pad_x * 2 if w.key else 0)
        needed = ww if not row else row_w + font.getlength(" ") + ww
        if row and needed > max_width:
            rows.append(row)
            row, row_w = [], 0
        row.append(i)
        row_w = needed
    if row:
        rows.append(row)

    line_h = int(size * 1.15)
    total_h = len(rows) * line_h
    top_y = int(height * y) - total_h // 2
    draw = ImageDraw.Draw(img)

    label = f"{number:02d} / {total:02d}"
    page_y = top_y - int(size * 0.55)
    draw.text((int(width * 0.08), page_y), label, font=small, fill=PAGE_NUMBER + (255,))

    for r, idxs in enumerate(rows):
        widths = [font.getlength(caption.words[i].text) + (pad_x * 2 if caption.words[i].key else 0)
                  for i in idxs]
        space = font.getlength(" ")
        line_w = sum(widths) + space * (len(idxs) - 1)
        x = (width - line_w) / 2
        base = top_y + r * line_h + line_h * 0.78

        for i, ww in zip(idxs, widths):
            word = caption.words[i]
            if t < word.start:
                x += ww + space
                continue
            if word.key:
                progress = min(1.0, (t - word.start) / wipe_time)
                strip_w = (ww - pad_x * 0.5) * _wipe(progress)
                if strip_w > 0:
                    top = base - size * 0.82
                    bottom = base + size * 0.12
                    draw.rectangle([x, top, x + strip_w, bottom], fill=PAPER_RED + (255,))
                draw.text((x + pad_x, base), word.text, font=font, fill=CREAM + (255,), anchor="ls")
            else:
                draw.text((x, base), word.text, font=font, fill=CREAM + (255,), anchor="ls")
            x += ww + space

    return img
