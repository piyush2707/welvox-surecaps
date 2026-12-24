"""The "explode" caption look: big condensed capitals that blast apart when the line ends.

The line holds in capitals while it is spoken. At the end, every letter flies outward,
spins and shrinks. The key word throws sparks in its own colour.
Draws one transparent frame at a time.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFont

WHITE = (255, 255, 255)
KEY_ORANGE = (255, 170, 60)
BLAST_TIME = 0.6   # seconds the blast takes


def draw_explode_frame(caption, t, width, height, font_path, y=0.64, number=1, total=1):
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    if t < caption.start:
        return img

    text = caption.text.upper()
    size = int(width * (0.2 if len(text) <= 14 else 0.15))
    max_width = width * 0.84
    while True:
        font = ImageFont.truetype(font_path, size)
        if font.getlength(text) <= max_width or size <= 30:
            break
        size -= 4

    gap = int(size * 0.2)
    words = caption.words
    labels = [w.text.upper() for w in words]
    widths = [font.getlength(s) for s in labels]
    line_w = sum(widths) + gap * (len(words) - 1)
    x = (width - line_w) / 2
    base_y = int(height * y)
    exiting = t > caption.end
    ex = min(1.0, max(0.0, (t - caption.end) / BLAST_TIME)) if exiting else 0.0
    rnd = random.Random(int(caption.start * 1000))

    draw = ImageDraw.Draw(img)
    for w, label, ww in zip(words, labels, widths):
        if t < w.start:
            x += ww + gap
            continue
        colour = KEY_ORANGE if w.key else WHITE
        for k, ch in enumerate(label):
            cw = font.getlength(ch)
            cx = x + font.getlength(label[:k])   # place each letter after all the ones before it
            if not exiting:
                # letters land one by one with a small drop
                land = min(1.0, (t - w.start) / 0.18)
                dy = (1 - land) * size * 0.4
                draw.text((cx, base_y + dy), ch, font=font, fill=colour + (255,), anchor="lm")
            else:
                a = rnd.uniform(0, math.tau)
                dist = size * rnd.uniform(1.2, 2.6) * ex
                ox = math.cos(a) * dist
                oy = math.sin(a) * dist
                scale = max(0.05, 1 - ex)
                alpha = int(255 * (1 - ex))
                if alpha <= 0:
                    continue
                glyph = Image.new("RGBA", (int(cw * 2 + size), int(size * 2)), (0, 0, 0, 0))
                gd = ImageDraw.Draw(glyph)
                gd.text((glyph.width / 2, glyph.height / 2), ch, font=font,
                        fill=colour + (alpha,), anchor="mm")
                glyph = glyph.rotate(math.degrees(a) * ex * 2, resample=Image.BICUBIC)
                new_size = (max(1, int(glyph.width * scale)), max(1, int(glyph.height * scale)))
                glyph = glyph.resize(new_size, Image.LANCZOS)
                img.alpha_composite(glyph, (int(cx + cw / 2 + ox - new_size[0] / 2),
                                            int(base_y + oy - new_size[1] / 2)))
                if w.key:
                    for _ in range(6):
                        sa = rnd.uniform(0, math.tau)
                        sd = size * rnd.uniform(0.6, 2.0) * ex
                        sr = max(2, size * 0.04 * (1 - ex))
                        sx, sy_ = cx + cw / 2 + math.cos(sa) * sd, base_y + math.sin(sa) * sd
                        draw.ellipse([sx - sr, sy_ - sr, sx + sr, sy_ + sr],
                                     fill=KEY_ORANGE + (alpha,))
        x += ww + gap

    return img
