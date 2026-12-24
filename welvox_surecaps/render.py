"""Burn captions into a video.

usage: python -m welvox_surecaps.render <video> <words.json> <out.mp4> [--font FONT_FILE] [--y 0.64] [--force] [--face] [--style plain|boxed]

The video's picture and sound are copied as they are. Only the captions are drawn on top.
"""
import argparse
import os
import shutil
import subprocess
import tempfile

from welvox_surecaps.words import load_words, group
from welvox_surecaps.ass import write_ass
from welvox_surecaps.check import check_captions
from welvox_surecaps.face import caption_y, face_for_video

DEFAULT_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def check_tools():
    for tool in ("ffmpeg", "ffprobe"):
        if shutil.which(tool) is None:
            raise SystemExit(f"{tool} is missing. Install FFmpeg first.")


def video_size(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", path],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    width, height = (int(n) for n in out.split("x"))
    return width, height


def render(video, words_path, out, font=DEFAULT_FONT, y=0.64, force=False, face=False, style="plain"):
    check_tools()
    captions = group(load_words(words_path))
    if not captions:
        raise SystemExit("No words found, so there is nothing to caption.")
    width, height = video_size(video)
    if face:
        y = caption_y(face_for_video(video), default=y)

    problems = check_captions(captions, font, width=width, height=height)
    if problems and not force:
        raise SystemExit("Fix these before rendering (or use --force):\n- " + "\n- ".join(problems))

    with tempfile.TemporaryDirectory() as tmp:
        ass_path = os.path.join(tmp, "captions.ass")
        write_ass(captions, ass_path, font, width=width, height=height, y=y, style=style)
        # FFmpeg needs ':' and '\' escaped inside a filter path
        escaped = ass_path.replace("\\", "/").replace(":", r"\:")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", video,
             "-vf", f"ass={escaped}",
             "-c:v", "libx264", "-crf", "18", "-preset", "medium",
             "-c:a", "copy", "-movflags", "+faststart", out],
            check=True,
        )
    return out, len(captions)


def main():
    p = argparse.ArgumentParser(description="Burn captions into a video.")
    p.add_argument("video")
    p.add_argument("words")
    p.add_argument("out")
    p.add_argument("--font", default=DEFAULT_FONT, help="path to a .ttf font file")
    p.add_argument("--y", type=float, default=0.64, help="caption height, 0 (top) to 1 (bottom)")
    p.add_argument("--force", action="store_true", help="render even if the checks find problems")
    p.add_argument("--face", action="store_true", help="move captions away from the speaker's face")
    p.add_argument("--style", default="plain", choices=["plain", "boxed"], help="caption look")
    args = p.parse_args()

    out, count = render(args.video, args.words, args.out, args.font, args.y,
                        args.force, args.face, args.style)
    print(f"Done: {out} ({count} captions)")


if __name__ == "__main__":
    main()
