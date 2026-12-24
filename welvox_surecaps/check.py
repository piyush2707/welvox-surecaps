"""Check captions before rendering, so problems show up in seconds, not after a long export.

Returns a list of problems. Each problem is a string that says what is wrong
and which caption it belongs to. An empty list means the captions look safe.
"""
import os

from welvox_surecaps.fit import DoesNotFit, fit

MIN_ON_SCREEN = 0.2    # seconds; shorter than this, viewers can't read it
MAX_ON_SCREEN = 7.0    # seconds; longer than this, it sits there too long


def check_captions(captions, font_path, width=1080, height=1920, max_size=90, min_size=48):
    problems = []

    if not os.path.isfile(font_path):
        return [f"font file not found: {font_path}"]

    max_width = width * 0.84
    previous_end = None

    for number, caption in enumerate(captions, 1):
        label = f"caption {number} ({caption.text!r})"
        duration = caption.end - caption.start

        if not caption.text.strip():
            problems.append(f"{label} is empty")

        if duration < MIN_ON_SCREEN:
            problems.append(f"{label} is on screen for only {duration:.2f}s")
        elif duration > MAX_ON_SCREEN:
            problems.append(f"{label} stays on screen for {duration:.1f}s")

        if previous_end is not None and caption.start < previous_end:
            problems.append(f"{label} starts before the previous caption ends")
        previous_end = caption.end

        try:
            size, _ = fit(caption.text, font_path, max_width, size=max_size, min_size=min_size)
            if size < min_size + 8:
                problems.append(f"{label} had to shrink to {size}px, which is hard to read")
        except DoesNotFit:
            problems.append(f"{label} cannot fit the screen width, even when shrunk")

    return problems
