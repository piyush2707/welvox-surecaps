# Welvox SureCaps

Animated captions for short videos that check themselves before export. By Welvox.

Most caption tools only tell you something went wrong after a long render. SureCaps measures the text with the real font first, wraps or shrinks lines that are too wide, and flags timing problems before FFmpeg starts.

## What it does

- Measures each caption with the actual font file, so wide letters and narrow letters are judged correctly.
- Wraps long captions into two lines before it shrinks them, and keeps the line breaks even.
- Groups words into captions at punctuation, at pauses, and by length.
- Checks the captions before rendering: missing font, captions that are too short or too long, overlapping captions, text that cannot fit, and text that had to shrink a lot.
- Burns the captions into your video with FFmpeg and copies the original audio unchanged.

## Requirements

- Python 3.9 or newer
- FFmpeg and FFprobe on your PATH
- Pillow (`pip install pillow`)
- A `.ttf` font file. The default is DejaVu Sans Bold on Linux.

## Usage

Your word timings go in a JSON file, one object per word:

```json
[
  {"w": "Seven", "s": 0.20, "e": 0.46},
  {"w": "free", "s": 0.46, "e": 0.78},
  {"w": "captions.", "s": 0.78, "e": 1.62}
]
```

Then run:

```
python -m welvox_surecaps.render my-video.mp4 my-video.words.json out.mp4
```

Options:

| Flag | What it does |
|---|---|
| `--font FILE` | Font file to use for measuring and drawing |
| `--y 0.64` | Caption height, from 0 (top) to 1 (bottom) |
| `--force` | Render even if the checks find problems |

If the checks find a problem, the render stops and lists what to fix. You can fix the timings, or use `--force` if you want to render anyway.

## Tests

```
pip install pillow pytest
python -m pytest -q tests
```

Some tests need FFmpeg. They are skipped if it isn't installed.

## Project layout

```
welvox_surecaps/
  fit.py      measures text and picks size and line breaks
  words.py    reads word timings and groups them into captions
  ass.py      writes the captions as an ASS subtitle file
  check.py    checks captions before rendering
  render.py   runs everything and burns the captions in
tests/
  test_surecaps.py
  test_check.py
```

## Known limits

- Tested with English text only. Other scripts, including Hindi, are not supported yet.
- Captions are placed at a fixed height. Automatic placement that avoids the speaker's face is planned but not built.
- Only the DejaVu font is tested. Other fonts should work, but check the result on a real video.
- Colour contrast is not checked, because the check doesn't look at the video frames.
- The effects from the original caption-styles project, such as smoke, particles and paper planes, are not included yet.
