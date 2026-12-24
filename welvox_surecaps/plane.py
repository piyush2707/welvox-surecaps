"""The "plane" caption look: a paper plane flies across the line and reveals the words behind it.

The reveal edge moves left to right over the caption's time on screen. The plane sits on that edge.
Key words are coral. Draws one transparent frame at a time.
"""
from PIL import Image, ImageChops, ImageDraw, ImageFont

WHITE = (255, 255, 255)
KEY_CORAL = (255, 122, 89)
PLANE_WHITE = (255, 255, 255)


def _ease(p):
    return p * p * (3 - 2 * p)


def draw_plane_frame(caption, t, width, height, font_path, y=0.64, number=1, total=1):
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    if t < caption.start:
        return img

    size = int(width * (0.09 if len(caption.text) <= 18 else 0.075))
    font = ImageFont.truetype(font_path, size)
    gap = int(size * 0.28)
    line_h = int(size * 1.25)
    max_width = width * 0.84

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
    duration = max(0.5, caption.end - caption.start)
    p = min(1.0, max(0.0, (t - caption.start) / duration))
    fade = 1.0 if t <= caption.end else max(0.0, 1 - (t - caption.end) / 0.25)

    n_rows = len(rows)
    for r, idxs in enumerate(rows):
        widths = [font.getlength(caption.words[i].text) for i in idxs]
        line_w = sum(widths) + gap * (len(idxs) - 1)
        x0 = (width - line_w) / 2
        base_y = top_y + r * line_h + line_h // 2
        # the plane flies row by row: this row's own progress, from 0 to 1
        q = min(1.0, max(0.0, p * n_rows - r))

        # the whole row on a layer, then cut it at the reveal edge
        layer = Image.new("RGBA", (width, line_h * 2), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        x = x0
        for i, ww in zip(idxs, widths):
            word = caption.words[i]
            colour = KEY_CORAL if word.key else WHITE
            ld.text((x, line_h // 2), word.text, font=font, fill=colour + (255,))
            x += ww + gap

        edge_x = x0 - size * 0.2 + (line_w + size * 0.4) * _ease(q)
        if q <= 0:
            continue
        if q < 1:
            mask = Image.new("L", layer.size, 0)
            ImageDraw.Draw(mask).rectangle([0, 0, max(0, edge_x), layer.size[1]], fill=255)
        else:
            mask = Image.new("L", layer.size, 255)
        alpha = layer.getchannel("A")
        layer.putalpha(ImageChops.multiply(alpha, mask).point(lambda a: int(a * fade)))
        img.alpha_composite(layer, (0, int(base_y - line_h // 2)))

        if 0 < q < 1 and fade > 0:
            s = size * 0.55
            cx, cy = edge_x, base_y - s * 0.1
            plane = [(cx + s, cy), (cx - s * 0.6, cy - s * 0.55), (cx - s * 0.2, cy),
                     (cx - s * 0.6, cy + s * 0.55)]
            pd = ImageDraw.Draw(img)
            pd.polygon(plane, fill=PLANE_WHITE + (int(255 * fade),), outline=(17, 17, 17, int(255 * fade)))

    return img
