# whisper-file

Convert audio/video files to SRT subtitle files using Whisper AI.

## Requirements

- Python 3.11+
- `ffmpeg` on PATH (for audio decoding from video/audio files)

## Installation

```bash
cd tmp/whisper-file
uv tool install --editable .
```

## Usage

```bash
whisper-file <infile> <outfile.srt>
```

### Options

| Flag | Description | Default |
|------|-------------|---------|
| `--model`, `-m` | Whisper model size | `large-v3` || `--max-chars`, `-c` | Max characters per subtitle line | `50` |
### Examples

```bash
# Transcribe a video file
whisper-file trials2b.mp4 trials2b.srt

# Use a smaller/faster model
whisper-file --model medium lecture.mp4 lecture.srt

# Wider subtitle lines (e.g. for desktop video players)
whisper-file --max-chars 80 lecture.mp4 lecture.srt

# Audio-only input
whisper-file interview.wav interview.srt
whisper-file podcast.ogg podcast.srt
```

## Supported Input Formats

Anything `ffmpeg` can decode: `.mp4`, `.mkv`, `.mov`, `.avi`, `.wav`, `.ogg`, `.mp3`, `.flac`, `.m4a`, etc.

## Output Format

Standard SRT (SubRip) subtitle file, compatible with Kdenlive, VLC, YouTube, and most video editors.

```srt
1
00:00:01,000 --> 00:00:04,500
Hello everyone! Welcome to this video.

2
00:00:05,200 --> 00:00:08,700
Today we're going to learn how to add subtitles.
```

## Models

| Model | Size | Speed | Quality |
|-------|------|-------|---------|
| `tiny` | ~75MB | fastest | lowest |
| `base` | ~145MB | fast | low |
| `small` | ~465MB | moderate | good |
| `medium` | ~1.5GB | slow | better |
| `large-v3` | ~3GB | slowest | best |

Models are downloaded automatically on first use to `~/.cache/huggingface/hub/`.
