# Video Transcriber

Batch transcribe video files to text and SRT subtitles using [faster-whisper](https://github.com/SYSTRAN/faster-whisper).

Point it at a folder of videos and it produces a `.txt` (plain transcript) and `.srt` (subtitles with timestamps) for each file.

## Requirements

- Python 3.9+
- [ffmpeg](https://ffmpeg.org/) installed and on PATH

## Setup

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

```bash
python transcribe.py <video_folder> [options]
```

**Examples:**

```bash
# Transcribe all videos in the current directory
python transcribe.py .

# Use a specific model and output directory
python transcribe.py ./lectures -o ./output --model large-v3

# Skip already-transcribed videos
python transcribe.py ./videos --skip-existing

# Auto-detect language
python transcribe.py ./videos --language auto
```

## Options

| Flag | Default | Description |
|------|---------|-------------|
| `folder` | `.` | Folder containing video files |
| `-o`, `--output-dir` | `transcribe_result` | Output folder for `.txt` and `.srt` files |
| `--model` | `medium` | Whisper model size: `tiny`, `base`, `small`, `medium`, `large-v2`, `large-v3` |
| `--language` | `en` | Language code, or `auto` for auto-detection |
| `--device` | `cpu` | `cpu` or `cuda` (GPU) |
| `--skip-existing` | off | Skip videos that already have a transcript |
| `--keep-audio` | off | Keep extracted `.wav` files after transcription |

## Supported Formats

`.mp4`, `.mkv`, `.webm`, `.avi`, `.mov`, `.m4v`, `.wmv`, `.flv`
