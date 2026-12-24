"""Render the pop style over a whole video, one frame at a time.

Each frame is drawn with pop.py and streamed to FFmpeg as raw RGBA pixels.
FFmpeg lays the frames over the video and copies the original audio.
"""
import subprocess

from welvox_surecaps.pop import draw_pop_frame


def video_info(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,r_frame_rate:format=duration",
         "-of", "default=nw=1", path],
        capture_output=True, text=True, check=True,
    ).stdout
    vals = dict(line.split("=", 1) for line in out.strip().splitlines())
    num, den = vals["r_frame_rate"].split("/")
    return int(vals["width"]), int(vals["height"]), float(num) / float(den), float(vals["duration"])


def render_pop(video, captions, out, font, y=0.64, tail=0.3):
    width, height, fps, duration = video_info(video)
    frames = int(duration * fps)

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", video,
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{width}x{height}", "-r", str(fps), "-i", "-",
        "-filter_complex", "[1:v]format=rgba[c];[0:v][c]overlay=0:0:format=auto,format=yuv420p[v]",
        "-map", "[v]", "-map", "0:a?",
        "-c:v", "libx264", "-crf", "18", "-preset", "medium",
        "-c:a", "copy", "-movflags", "+faststart", out,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    blank = bytes(width * height * 4)
    try:
        for i in range(frames):
            t = i / fps
            caption = next((c for c in captions if c.start <= t <= c.end + tail), None)
            if caption is None:
                proc.stdin.write(blank)
            else:
                img = draw_pop_frame(caption, t, width, height, font, y=y)
                proc.stdin.write(img.tobytes())
    finally:
        proc.stdin.close()
        code = proc.wait()
    if code != 0:
        raise SystemExit(f"ffmpeg failed with code {code}")
    return out, frames
