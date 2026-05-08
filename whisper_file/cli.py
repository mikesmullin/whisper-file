"""
whisper-file: Convert audio/video files to SRT subtitles using Whisper AI.

Usage:
    whisper-file <infile> <outfile.srt>

Supported input formats: .mp4, .mkv, .mov, .avi, .wav, .ogg, .mp3, .flac, .m4a, etc.
(anything ffmpeg can decode)
"""

import sys
from pathlib import Path

import torch  # noqa: F401 – importing torch first registers CUDA lib paths for ctranslate2
from faster_whisper import WhisperModel


def seconds_to_srt_time(seconds: float) -> str:
    """Convert fractional seconds to SRT timestamp HH:MM:SS,mmm."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds % 1) * 1000))
    # Guard against rounding to 1000ms
    if millis >= 1000:
        millis = 999
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def split_text(text: str, max_chars: int) -> list[str]:
    """Split text into chunks at word boundaries, each at most max_chars long."""
    if len(text) <= max_chars:
        return [text]
    words = text.split()
    chunks = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip() if current else word
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                chunks.append(current)
            # Single word longer than max — keep it whole rather than drop it
            current = word
    if current:
        chunks.append(current)
    return chunks


def transcribe_to_srt(
    infile: str,
    outfile: str,
    model_size: str = "large-v3",
    max_chars: int = 50,
) -> None:
    inpath = Path(infile)
    outpath = Path(outfile)

    if not inpath.exists():
        print(f"error: input file not found: {inpath}", file=sys.stderr)
        sys.exit(1)

    print(f"loading model: {model_size} ...", file=sys.stderr)
    model = WhisperModel(model_size, device="auto", compute_type="default")

    print(f"transcribing: {inpath} ...", file=sys.stderr)
    segments, info = model.transcribe(
        str(inpath),
        beam_size=5,
        vad_filter=True,
        log_progress=True,
    )

    print(
        f"language: {info.language}  prob: {info.language_probability:.2%}",
        file=sys.stderr,
    )

    srt_blocks = []
    counter = 1
    for segment in segments:
        text = segment.text.strip()
        if not text:
            continue
        chunks = split_text(text, max_chars)
        # Distribute the segment's time range evenly across chunks
        seg_duration = segment.end - segment.start
        chunk_dur = seg_duration / len(chunks)
        for j, chunk in enumerate(chunks):
            t_start = seconds_to_srt_time(segment.start + j * chunk_dur)
            t_end = seconds_to_srt_time(segment.start + (j + 1) * chunk_dur)
            srt_blocks.append(f"{counter}\n{t_start} --> {t_end}\n{chunk}")
            counter += 1

    srt_content = "\n\n".join(srt_blocks) + "\n"
    outpath.write_text(srt_content, encoding="utf-8")

    print(f"wrote {len(srt_blocks)} segments → {outpath}", file=sys.stderr)


def main() -> None:
    args = sys.argv[1:]

    # Parse optional flags
    model_size = "large-v3"
    max_chars = 50
    filtered = []
    i = 0
    while i < len(args):
        if args[i] in ("--model", "-m") and i + 1 < len(args):
            model_size = args[i + 1]
            i += 2
        elif args[i] in ("--max-chars", "-c") and i + 1 < len(args):
            max_chars = int(args[i + 1])
            i += 2
        else:
            filtered.append(args[i])
            i += 1

    if len(filtered) != 2:
        print(
            "usage: whisper-file [--model <model>] [--max-chars <n>] <infile> <outfile>",
            file=sys.stderr,
        )
        print("  models: tiny, base, small, medium, large-v3 (default)", file=sys.stderr)
        print("  --max-chars: max subtitle line length in chars (default: 50)", file=sys.stderr)
        sys.exit(1)

    transcribe_to_srt(filtered[0], filtered[1], model_size=model_size, max_chars=max_chars)


if __name__ == "__main__":
    main()
