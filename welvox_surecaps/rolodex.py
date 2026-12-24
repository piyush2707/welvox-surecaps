"""The "rolodex" caption look: each word flips down into place as it is spoken.

Pillow has no 3D, so the flip is a squash: the word grows from a thin line to full height
while it fades in. Key words are yellow. Draws one transparent frame at a time.
"""
from PIL import Image, ImageDraw, ImageFont

KEY_YELLOW = (255, 210, 63)
WHITE = (255, 255, 255)


def _flip(p):
    """0 to 1 with a quick start and a soft landing."""
    return 1 - (1 - p) ** 3


def draw_rolodex_frame(caption, t, width, height, font_path, y=0.64, flip_time=0.42,
                       number=1, total=1):
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    if not any(t >= w.start for w in caption.words):
        return img

    size = int(width * (0.095 if len(caption.text) <= 18 else 0.08))
    font = ImageFont.truetype(font_path, size)
    gap = int(size * 0.3)
    line_h = int(size * 1.25)
    max_width = width * 0.84

    # wrap into rows
    rows, row, row_w = [], [], 0
    for i, w in enumerate(caption.words):
        ww = font.getlength(w.text)
        needed = ww if not row else row_w + gap + ww
        if row and needed > max_width:
            rows.append(row)
            row, row_w = [], 0
        row.append(i)
        row_w = needed
    if row:
        rows.append(row)

    total_h = len(rows) * line_h
    top_y = int(height * y) - total_h // 2

    for r, idxs in enumerate(rows):
        widths = [font.getlength(caption.words[i].text) for i in idxs]
        line_w = sum(widths) + gap * (len(idxs) - 1)
        x = (width - line_w) / 2
        base_y = top_y + r * line_h + line_h // 2

        for i, ww in zip(idxs, widths):
            word = caption.words[i]
            if t >= word.start:
                p = min(1.0, (t - word.start) / flip_time)
                sy = max(0.02, _flip(p))
                colour = KEY_YELLOW if word.key else WHITE
                bb = font.getbbox(word.text)
                tw, th = bb[2] - bb[0] + 4, bb[3] - bb[1] + 4
                layer = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
                ImageDraw.Draw(layer).text((2 - bb[0], 2 - bb[1]), word.text, font=font,
                                           fill=colour + (255,))
                new_h = max(1, int(th * sy))
                squashed = layer.resize((tw, new_h), Image.LANCZOS)
                squashed.putalpha(squashed.getchannel("A").point(lambda a: int(a * min(1, p * 1.6))))
                img.alpha_composite(squashed, (int(x), int(base_y - new_h / 2)))
            x += ww + gap

    return img
