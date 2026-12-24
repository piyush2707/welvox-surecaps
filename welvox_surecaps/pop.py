"""The "pop" caption look: coloured blocks with black outlines and hard shadows.

Each word pops in at the moment it is spoken. Key words get a purple block with a star.
Long captions wrap into rows. Every word has its place from the start, so words
do not jump around when they appear.
This module draws one frame at a time as a transparent image, so FFmpeg can lay it over the video.
"""
import math

from PIL import Image, ImageDraw, ImageFont

BLOCK_COLOURS = [(198, 255, 61), (255, 214, 10), (255, 143, 216), (255, 255, 255)]
KEY_COLOUR = (138, 60, 255)
STAR_COLOUR = (255, 214, 10)
INK = (17, 17, 17)


def _ease_out_back(p):
    """0 to 1 with a small overshoot, so a word lands with a bounce."""
    c = 1.70158
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2


def _star_points(cx, cy, outer, inner):
    """Points of a five-pointed star centred on (cx, cy)."""
    pts = []
    for i in range(10):
        r = outer if i % 2 == 0 else inner
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _pad(font):
    size = font.size
    return int(size * 0.5), int(size * 0.28)


def _layout(words, font, max_width, gap):
    """Group the words into rows that fit max_width. Returns a list of rows.

    Each row is a list of (word_index, text_width, text_height, text_box).
    """
    items = []
    for i, w in enumerate(words):
        tb = font.getbbox(w.text)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        items.append((i, tw, th, tb))

    rows, row, row_w = [], [], 0
    for item in items:
        bw = item[1] + _pad(font)[0] * 2
        needed = bw if not row else row_w + gap + bw
        if row and needed > max_width:
            rows.append(row)
            row, row_w = [], 0
        row.append(item)
        row_w = (row_w + gap + bw) if row_w else bw
    if row:
        rows.append(row)
    return rows


def draw_pop_frame(caption, t, width, height, font_path, y=0.64, pop_time=0.18):
    """Draw the caption as it looks at time `t` (seconds). Returns an RGBA image.

    `caption` is a Caption from words.py. A word is not drawn before its start time.
    """
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    if not any(t >= w.start for w in caption.words):
        return img

    size = int(width * 0.075)
    font = ImageFont.truetype(font_path, size)
    pad_x, pad_y = _pad(font)
    border = max(3, size // 18)
    shadow = max(4, size // 12)
    gap = int(size * 0.2)
    row_gap = int(size * 0.35)
    max_width = width * 0.84

    rows = _layout(caption.words, font, max_width, gap)
    block_h = max(item[2] for row in rows for item in row) + pad_y * 2
    total_h = len(rows) * block_h + (len(rows) - 1) * row_gap
    top_y = int(height * y) - total_h // 2

    draw = ImageDraw.Draw(img)
    for r, row in enumerate(rows):
        row_w = sum(item[1] + pad_x * 2 for item in row) + gap * (len(row) - 1)
        x = (width - row_w) // 2
        cy = top_y + r * (block_h + row_gap) + block_h // 2

        for i, tw, th, tb in row:
            word = caption.words[i]
            bw = tw + pad_x * 2
            if t < word.start:
                x += bw + gap
                continue

            progress = min(1.0, (t - word.start) / pop_time)
            scale = _ease_out_back(progress) if progress < 1 else 1.0
            sw, sh = max(1, int(bw * scale)), max(1, int(block_h * scale))
            left, top = x + bw // 2 - sw // 2, cy - sh // 2

            if word.key:
                fill, text_colour = KEY_COLOUR, (255, 255, 255)
            else:
                fill, text_colour = BLOCK_COLOURS[i % len(BLOCK_COLOURS)], INK

            draw.rounded_rectangle([left + shadow, top + shadow, left + sw + shadow, top + sh + shadow],
                                   radius=int(size * 0.2), fill=INK)
            draw.rounded_rectangle([left, top, left + sw, top + sh],
                                   radius=int(size * 0.2), fill=fill + (255,),
                                   outline=INK, width=border)

            if word.key and scale > 0.6:
                r_star = int(size * 0.32) * scale
                sx, sy = left + sw - size * 0.05, top + size * 0.02
                draw.polygon(_star_points(sx, sy, r_star, r_star * 0.45), fill=STAR_COLOUR + (255,),
                             outline=INK, width=border)

            if scale > 0.6:
                text_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
                td = ImageDraw.Draw(text_layer)
                tx = (sw - tw) // 2 - tb[0]
                ty = (sh - th) // 2 - tb[1]
                td.text((tx, ty), word.text, font=font, fill=text_colour + (255,))
                img.alpha_composite(text_layer, (left, top))

            x += bw + gap

    return img
