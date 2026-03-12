# Batch Video Transcription (Whisper)

Transcribe all videos in a folder to `.txt` and `.srt` using **faster-whisper**. No cloud, no per-minute cost — runs locally.

**Your setup:** AMD 7900 XTX, English videos in one folder. The script uses CPU (faster-whisper doesn’t use AMD GPUs on Windows yet) and is still much faster than the original Whisper.

---

## 1. Prerequisites

- **Python 3.10+**
- **ffmpeg** — must be installed and on your PATH  
  - Download: https://ffmpeg.org/download.html  
  - Or: `winget install ffmpeg`

---

## 2. Setup

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux / WSL (bash/zsh):**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

The first run will download the Whisper model (e.g. ~1.5 GB for `medium`).

---

## 3. Run

Put your Kubernetes course videos in a folder, then:

```powershell
# Transcribe all videos in k8s_course; outputs go to transcribe_result/
python transcribe.py k8s_course

# Or use a full path (Windows path works in WSL too)
python transcribe.py "C:\path\to\kubernetes\videos"
```

Videos are processed **one by one**. For each video you get, in the **transcribe_result** folder (created if missing):

- `VideoName.mp4.txt` — full transcript (plain text)
- `VideoName.mp4.srt` — subtitles with timestamps

---

## 4. Options

| Option | Description |
|--------|-------------|
| `-o`, `--output-dir DIR` | Folder for .txt and .srt files (default: `transcribe_result`). |
| `--model tiny \| base \| small \| medium \| large-v2 \| large-v3` | `medium` = good balance (default). `large-v3` = best quality, slower. |
| `--language en` | Language code (default: `en`). Use `auto` to detect. |
| `--skip-existing` | Don’t re-transcribe if a `.txt` already exists in the output folder. |
| `--keep-audio` | Keep temporary `.wav` files (for debugging). |

**Examples:**

```powershell
# Best quality, slower (good for final pass)
python transcribe.py "C:\Videos\k8s" --model large-v3

# Skip videos already done (resume a long run)
python transcribe.py "C:\Videos\k8s" --skip-existing
```

---

## 5. Rough speed (CPU, medium model)

- **~2–5× realtime** on a modern CPU (e.g. 1 hour of video ≈ 12–30 min to transcribe).
- A **10–15 minute video** can easily take **5–15+ minutes** to transcribe on CPU. It’s slow, not stuck.
- The script now prints progress every 20 segments (e.g. `... transcribing (1:23 of audio so far)`). If that counter advances, it’s working.
- For a quicker test run, use `--model small` or `--model base` (faster, slightly lower quality). Many hours will take a while; use `--skip-existing` and run in batches if needed.

---

## 6. AMD GPU (7900 XTX)

Whisper/faster-whisper don’t support AMD GPUs on Windows yet (they target NVIDIA CUDA). So the script uses **CPU**. If you later use a machine with an NVIDIA GPU, run with `--device cuda` for a big speedup.
