#!/usr/bin/env python3
"""
Batch transcribe all videos in a folder using faster-whisper.
Processes one video at a time and writes .txt and .srt into an output folder (default: transcribe_result).
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

# Video extensions we'll look for
VIDEO_EXTENSIONS = {".mp4", ".mkv", ".webm", ".avi", ".mov", ".m4v", ".wmv", ".flv"}


def normalize_path(path: Path) -> Path:
    """Convert Windows path to WSL/Linux path when running on a POSIX system."""
    path_str = str(path)
    # e.g. C:\Users\... or C:/Users/... -> /mnt/c/Users/...
    match = re.match(r"^([A-Za-z]):[\\/](.*)$", path_str)
    if match and sys.platform != "win32":
        drive, rest = match.group(1).lower(), match.group(2)
        return Path(f"/mnt/{drive}/{rest.replace(chr(92), '/')}")
    return path


def extract_audio(video_path: Path, audio_path: Path) -> bool:
    """Extract audio from video to 16kHz mono WAV (good for Whisper)."""
    try:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i", str(video_path),
                "-vn",
                "-acodec", "pcm_s16le",
                "-ar", "16000",
                "-ac", "1",
                str(audio_path),
            ],
            check=True,
            capture_output=True,
        )
        return True
    except subprocess.CalledProcessError as e:
        print(f"  [ERROR] ffmpeg failed: {e.stderr.decode()[:200]}", file=sys.stderr)
        return False
    except FileNotFoundError:
        print("  [ERROR] ffmpeg not found. Install it and add to PATH.", file=sys.stderr)
        return False


def format_srt_time(seconds: float) -> str:
    """Convert seconds to SRT timestamp HH:MM:SS,mmm."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds % 1) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def run_whisper(audio_path: Path, model_size: str, language: str, device: str, verbose: bool = True):
    """Run faster-whisper and return segments."""
    from faster_whisper import WhisperModel
    model = WhisperModel(model_size, device=device, compute_type="float32")
    lang = None if (language in ("auto", "")) else language
    segments, _ = model.transcribe(str(audio_path), language=lang)
    result = []
    for i, seg in enumerate(segments):
        result.append(seg)
        if verbose and (i + 1) % 20 == 0:
            mins = int(seg.end // 60)
            secs = int(seg.end % 60)
            print(f"  ... transcribing ({mins}:{secs:02d} of audio so far)")
    return result


def write_txt(segments, out_path: Path) -> None:
    with open(out_path, "w", encoding="utf-8") as f:
        for s in segments:
            f.write(s.text.strip() + " ")
        f.write("\n")


def write_srt(segments, out_path: Path) -> None:
    with open(out_path, "w", encoding="utf-8") as f:
        for i, s in enumerate(segments, 1):
            start = format_srt_time(s.start)
            end = format_srt_time(s.end)
            text = (s.text or "").strip().replace("\n", " ")
            f.write(f"{i}\n{start} --> {end}\n{text}\n\n")


def main():
    parser = argparse.ArgumentParser(description="Batch transcribe videos with Whisper")
    parser.add_argument(
        "folder",
        type=Path,
        nargs="?",
        default=Path("."),
        help="Folder containing video files (default: current directory)",
    )
    parser.add_argument(
        "-o", "--output-dir",
        type=Path,
        default=Path("transcribe_result"),
        help="Folder for .txt and .srt outputs (default: transcribe_result)",
    )
    parser.add_argument(
        "--model",
        choices=["tiny", "base", "small", "medium", "large-v2", "large-v3"],
        default="medium",
        help="Whisper model: faster/smaller vs more accurate (default: medium)",
    )
    parser.add_argument(
        "--language",
        default="en",
        help="Language code (default: en). Use empty string or 'auto' for auto-detect.",
    )
    parser.add_argument(
        "--device",
        choices=["cpu", "cuda"],
        default="cpu",
        help="Device. Use cpu for AMD GPUs on Windows (default: cpu)",
    )
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        help="Skip videos that already have a .txt transcript",
    )
    parser.add_argument(
        "--keep-audio",
        action="store_true",
        help="Keep temporary extracted audio files",
    )
    args = parser.parse_args()

    folder = normalize_path(args.folder).resolve()
    if not folder.is_dir():
        print(f"Not a directory: {folder}", file=sys.stderr)
        sys.exit(1)

    out_dir = normalize_path(args.output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    videos = sorted(
        f for f in folder.iterdir()
        if f.is_file() and f.suffix.lower() in VIDEO_EXTENSIONS
    )
    if not videos:
        print(f"No video files found in {folder}", file=sys.stderr)
        sys.exit(1)

    print(f"Found {len(videos)} video(s). Output: {out_dir}. Model: {args.model}, device: {args.device}\n")

    for i, video_path in enumerate(videos, 1):
        base_name = video_path.name
        txt_path = out_dir / (base_name + ".txt")
        srt_path = out_dir / (base_name + ".srt")

        if args.skip_existing and txt_path.exists():
            print(f"[{i}/{len(videos)}] Skipping (exists): {video_path.name}")
            continue

        print(f"[{i}/{len(videos)}] {video_path.name}")

        audio_path = video_path.with_suffix(".whisper_audio.wav")
        if not extract_audio(video_path, audio_path):
            continue

        print("  Transcribing (this can take a while on CPU)...")
        try:
            segments = run_whisper(audio_path, args.model, args.language, args.device)
            write_txt(segments, txt_path)
            write_srt(segments, srt_path)
            print(f"  -> {out_dir.name}/{txt_path.name}, {out_dir.name}/{srt_path.name}")
        finally:
            if not args.keep_audio and audio_path.exists():
                audio_path.unlink()

    print("\nDone.")


if __name__ == "__main__":
    main()
