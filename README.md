# Welvox SureCaps

Animated captions for short videos that check themselves before export. By Welvox.

Most caption tools only tell you something went wrong after a long render. SureCaps measures the text with the real font first, wraps or shrinks lines that are too wide, and flags timing problems before FFmpeg starts.

SureCaps is also a Claude skill. Type `/surecaps` and Claude runs the steps for you.

## What it does

- Makes a word-timings file from speech, using faster-whisper.
- Measures each caption with the actual font file, so wide and narrow letters are judged correctly.
- Wraps long captions into lines before shrinking them, and keeps the line breaks even.
- Checks the captions before rendering: missing font, captions that are too short or too long, overlapping captions, text that cannot fit, and text that had to shrink a lot.
- Keeps captions off the speaker's face, using a simple face detector.
- Supports Hindi and other Devanagari text, with correct conjuncts and vowel signs.
- Highlights key words in a second colour.
- Burns the captions into the video with FFmpeg and copies the original audio unchanged.

## Caption styles

| Style | Look |
|---|---|
| `plain` | White text with a dark outline. The default. |
| `boxed` | Text on a solid dark box. |
| `pop` | Coloured blocks that pop in as each word is spoken, with a star on key words. |
| `editorial` | Serif text, with the key word on a red strip and a page number. |
| `rolodex` | Words flip into place one at a time. |
| `plane` | A paper plane flies across the line and reveals the words. |
| `typer` | Letters are typed in step with the speech, with a blinking cursor. |
| `smoke` | Words dissolve into smoke when the line ends. |
| `explode` | Capital letters hold, then blast apart when the line ends. |

The `plain` and `boxed` styles use FFmpeg's subtitle engine and are the fastest. The other styles draw each frame in Python, so they take longer on long videos.

## Requirements

- Python 3.9 or newer
- FFmpeg and FFprobe on your PATH
- Python packages: `pip install pillow numpy opencv-python-headless faster-whisper pytest`
- A `.ttf` font file. The default is DejaVu Sans Bold on Linux.

## Usage

Create a word-timings file from your video:

```
python -m welvox_surecaps.transcribe my-video.mp4
```

This writes `my-video.words.json`. The first run downloads a speech model, so it may take a few minutes. You can change the model with `--model tiny|base|small|medium`.

Then render the captions:

```
python -m welvox_surecaps.render my-video.mp4 my-video.words.json out.mp4
```

Options:

| Flag | What it does |
|---|---|
| `--style NAME` | Caption look, from the table above. Default `plain`. |
| `--face` | Move the captions away from the speaker's face. |
| `--font FILE` | Font file to use for measuring and drawing. |
| `--y 0.64` | Caption height, from 0 (top) to 1 (bottom). |
| `--force` | Render even if the checks find problems. |

If the checks find a problem, the render stops and lists what to fix. Fix the timings, or use `--force` if you want to render anyway.

You can also edit the word file by hand. Each word is an object with its text, start time and end time in seconds. Add `"k": true` to mark a key word:

```json
[
  {"w": "Seven", "s": 0.20, "e": 0.46},
  {"w": "free", "s": 0.46, "e": 0.78, "k": true},
  {"w": "captions.", "s": 0.78, "e": 1.62}
]
```

## Use it as a Claude skill

Copy the project folder, with `SKILL.md` at its top level, into `~/.claude/skills/surecaps`. Restart Claude Code, then type `/surecaps` and give it a video. Claude will transcribe it, check the words, render the captions and send you the file.

## Tests

```
python -m pytest -q tests
```

The suite has 44 tests. Some tests need FFmpeg, and some need the test font or the test photo. Tests that need something missing are skipped, not failed.

## Project layout

```
welvox_surecaps/
  ass.py         writes the plain and boxed styles as an ASS subtitle file
  check.py       checks captions before rendering
  editorial.py   the editorial style
  explode.py     the explode style
  face.py        finds the speaker's face and places captions around it
  fit.py         measures text and picks size and line breaks
  pop.py         the pop style
  pop_render.py  streams frames to FFmpeg for the frame-based styles
  plane.py       the plane style
  render.py      runs everything and burns the captions in
  rolodex.py     the rolodex style
  smoke.py       the smoke style
  transcribe.py  makes the word-timings file from speech
  typer.py       the typer style
  words.py       reads word timings and groups them into captions
  data/          face detection model
tests/
  fixtures/      Hindi test font
  test_check.py
  test_face.py
  test_hindi.py
  test_styles.py
  test_surecaps.py
  test_transcribe.py
SKILL.md         Claude skill instructions
```

## Known limits

- The face detector is basic. It can miss a face that is turned away or in very dark light. It also protects the face only, so captions can still cover the body.
- Only English and Hindi text were tested. Other scripts may not wrap or measure correctly.
- The frame-based styles are simpler than the browser versions they were inspired by. The rolodex flip is a squash, not a true 3D turn, and the smoke is drawn as soft circles.
- Speech-to-words depends on the model. Check the timings on your own footage, especially for Hindi.
- Colour contrast is not checked, because the quality check doesn't look at the video frames.

## Credits

The idea of caption styles driven by the video's own clock came from the open-source project claude-caption-styles by Vibha Ramprakash. The code in this project is new, and it doesn't copy that project's code.

The Hindi test font is Noto Sans Devanagari, under the SIL Open Font License. The face detector is OpenCV's Haar cascade file, `haarcascade_frontalface_default.xml`, which is under the Intel licence for OpenCV, a BSD-style licence. Its original licence notice is kept at the top of the file.
