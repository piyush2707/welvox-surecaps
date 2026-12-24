def render(video, words_path, out, font=DEFAULT_FONT, y=0.64):
    check_tools()
    captions = group(load_words(words_path))
    if not captions:
        raise SystemExit("No words found, so there is nothing to caption.")
    width, height = video_size(video)

    with tempfile.TemporaryDirectory() as tmp:
        ass_path = os.path.join(tmp, "captions.ass")
        write_ass(captions, ass_path, font, width=width, height=height, y=y)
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
