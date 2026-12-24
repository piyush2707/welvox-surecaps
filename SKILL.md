---
name: surecaps
description: "Burn animated captions into a short video, timed to the speech, and check them before export so text does not run off screen or cover the speaker's face. Trigger when someone types /surecaps, asks to caption or subtitle a video or reel, or wants captions that fit the screen. Built by Welvox."
---

# /surecaps: captions that check themselves

Takes a video and returns the same video with captions burned in. The picture and sound are copied unchanged. Before export, the captions are checked for text that is too wide, captions that flash too fast or stay too long, overlapping captions, and missing fonts.

## Setup (first time only)

Check these first and install only what is missing:

- Python 3.9 or newer
- FFmpeg and FFprobe (Mac: `brew install ffmpeg`, Windows: `winget install ffmpeg`)
- Python packages: `pip install pillow opencv-python-headless numpy faster-whisper`

Run the commands from this skill's folder, the one that contains `welvox_surecaps/`.

## Steps

1. **Get the words.** If there is no `<video>.words.json` next to the video, run:
   `python -m welvox_surecaps.transcribe <video>`
   The first run downloads a speech model, so it may take a few minutes. Tell the user this.

2. **Tidy the words.** Open the JSON and fix misheard words, names and brand spellings. Keep the timings as they are. If you are not sure what someone said, ask the user instead of guessing.

3. **Decide the placement.** If the speaker's face is on screen, add `--face`, which keeps the captions off it. If the video has no face, leave it out.

4. **Render.** Run:
   `python -m welvox_surecaps.render <video> <video>.words.json <output>.mp4 [--face]`
   Pass `--font <file.ttf>` if the user needs a different font. The default is DejaVu Sans Bold.

5. **If the checks fail,** the render stops and lists the problems. Fix the timings in the JSON and run again. Use `--force` only if the user asks for it, because captions with those problems may look wrong.

6. **Report back.** Give the user the path of the output file and the number of captions. Keep it to two sentences.

## Options

| Flag | What it does |
|---|---|
| `--y <0-1>` | Caption height from the top of the frame. Default 0.64. |
| `--face` | Move captions away from the speaker's face. |
| `--force` | Render even when the checks find problems. |
| `--font <file>` | Use a different `.ttf` font. |

## Limits to tell the user

- English and Hindi text are tested. Other scripts may not wrap or measure correctly.
- The face check protects the face only. Captions can still cover the body.
- The face detector can miss a face that is turned away or in very dark light.
- Only plain text captions are available for now. The animated styles from the original caption pack are not included yet.
