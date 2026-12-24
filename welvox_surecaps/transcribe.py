"""Make a word-timings file from a video's speech.

usage: python -m welvox_surecaps.transcribe <video> [--model base] [--out FILE]

Writes <video>.words.json next to the video, in the format render.py reads.
Needs faster-whisper (pip install faster-whisper). The first run downloads the model.
Set the model with --model or the WHISPER_MODEL environment variable:
tiny, base, small, medium. Bigger is more accurate and slower.
"""
import argparse
import json
import os


def words_from_segments(segments):
    """Turn transcriber segments into our word list. Skips empty and bad timings."""
    words = []
    for segment in segments:
        for w in segment.words or []:
            text = w.word.strip()
            if not text or w.end < w.start:
                continue
            words.append({"w": text, "s": round(w.start, 2), "e": round(w.end, 2)})
    return words


def transcribe(video, out=None, model_name=None):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise SystemExit("faster-whisper is missing. Run: pip install faster-whisper")

    model_name = model_name or os.environ.get("WHISPER_MODEL", "base")
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(video, word_timestamps=True, vad_filter=True)

    words = words_from_segments(segments)
    if not words:
        raise SystemExit("No speech found in the video.")

    if out is None:
        out = os.path.splitext(video)[0] + ".words.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False, indent=1)
    return out, len(words)


def main():
    p = argparse.ArgumentParser(description="Make a word-timings file from a video.")
    p.add_argument("video")
    p.add_argument("--model", default=None, help="tiny, base, small or medium")
    p.add_argument("--out", default=None, help="output JSON path")
    args = p.parse_args()

    out, count = transcribe(args.video, args.out, args.model)
    print(f"Done: {out} ({count} words)")


if __name__ == "__main__":
    main()
