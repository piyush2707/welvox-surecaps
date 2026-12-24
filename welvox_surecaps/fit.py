"""Work out how a caption line should sit on screen.

We measure the real text with the real font instead of counting letters,
because "WWWW" and "iiii" are nowhere near the same width.
"""
from itertools import combinations

from PIL import ImageFont


class DoesNotFit(Exception):
    pass


def splits(words, count):
    """Every way to break the words into `count` lines, keeping their order."""
    for cuts in combinations(range(1, len(words)), count - 1):
        edges = (0, *cuts, len(words))
        yield [" ".join(words[a:b]) for a, b in zip(edges, edges[1:])]


def fit(text, font_path, max_width, size=90, min_size=48, max_lines=2):
    """Return (font_size, lines). Widths and sizes are in pixels.

    One line at full size is best. If that is too wide we wrap,
    and only after that do we start shrinking the text.
    """
    words = text.split()
    if not words:
        return size, []

    for current in range(size, min_size - 1, -2):
        font = ImageFont.truetype(font_path, current)

        for count in range(1, min(max_lines, len(words)) + 1):
            # most even split first, so we don't leave one tiny word alone
            best = min(
                splits(words, count),
                key=lambda lines: max(font.getlength(l) for l in lines),
            )
            if all(font.getlength(l) <= max_width for l in best):
                return current, best

    raise DoesNotFit(
        f"{text!r} is too wide for {max_width}px, even at size {min_size}"
    )
