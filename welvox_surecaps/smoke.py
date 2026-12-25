"""The "smoke" caption look: chunky words that dissolve into smoke when the line ends.

The words fade in as they are spoken. When the line is over, each letter drifts up,
blurs and fades, and small soft puffs rise from it. The key word smokes in its own colour.
Draws one transparent frame at a time.
"""
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

WHITE = (255, 255, 255)
KEY_CORAL = (255, 122, 89)
EXIT_TIME = 0.7   # seconds the smoke takes to clear


def _puffs(seed, n, width_px, height_px):
    """Fixed random puffs for one caption, so every frame is the same."""
    rnd = random.Random(seed)
    return [(rnd.uniform(0, width_px), rnd.uniform(0, height_px * 0.5),
             rnd.uniform(0.6, 1.4), rnd.uniform(0, 1)) for _ in range(n)]


def draw_smoke_frame(caption, t, width, height, font_path, y=0.64, number=1, total=1):
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    if t < caption.start:
        return img

    size = int(width * (0.11 if len(caption.text) <= 18 else 0.09))
    max_width = width * 0.84
    while True:
        font = ImageFont.truetype(font_path, size)
        if font.getlength(caption.text) <= max_width or size <= 30:
            break
        size -= 2

    gap = int(size * 0.28)
    words = caption.words
    widths = [font.getlength(w.text) for w in words]
    line_w = sum(widths) + gap * (len(words) - 1)
    x = (width - line_w) / 2
    base_y = int(height * y)
    exiting = t > caption.end
    ex = min(1.0, max(0.0, (t - caption.end) / EXIT_TIME)) if exiting else 0.0

    layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for w, ww in zip(words, widths):
        if t >= w.start:
            fade_in = min(1.0, (t - w.start) / 0.2)
            colour = KEY_CORAL if w.key else WHITE
            # each letter lifts and fades a little more than the last, so it looks like it dissolves
            cursor = x
            for k, ch in enumerate(w.text):
                cw = font.getlength(ch)
                lift = ex * size * (0.8 + 0.1 * k)
                alpha = int(255 * fade_in * (1 - ex))
                if alpha > 0:
                    ld.text((cursor, base_y - lift), ch, font=font,
                            fill=colour + (alpha,), anchor="lm")
                cursor += cw
        x += ww + gap

    if ex > 0:
        layer = layer.filter(ImageFilter.GaussianBlur(radius=size * 0.12 * ex))
    img.alpha_composite(layer)

    if exiting and ex < 1:
        puffs = ImageDraw.Draw(img)
        for px, py, scale, seed in _puffs(caption.start * 1000 + 7, 18, line_w, size * 3):
            px = (width - line_w) / 2 + px * (line_w / max(1, width))
            rise = ex * size * 2.5 * (0.5 + seed)
            r = size * 0.18 * scale * (0.5 + ex)
            a = int(110 * (1 - ex) * (0.4 + seed * 0.6))
            cx, cy = px, base_y - rise - py * 0.2
            puffs.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(235, 235, 235, a))

    return img
