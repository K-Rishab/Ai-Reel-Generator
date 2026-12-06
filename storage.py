"""Owns the job-folder layout on disk. No other file builds these paths."""
import json
import os
import shutil
import time
import uuid
from pathlib import Path

import config


class Job:
    def __init__(self, job_id: str):
        self.id = job_id
        self.dir = config.UPLOAD_DIR / job_id
        self.text_path = self.dir / "desc.txt"
        self.voice_path = self.dir / "voice.txt"
        self.audio_path = self.dir / "audio.mp3"
        self.ready_path = self.dir / "READY"
        self.status_path = self.dir / "status.json"
        self.output_path = config.REELS_DIR / f"{job_id}.mp4"

    def text(self) -> str:
        return self.text_path.read_text(encoding="utf-8")

    def voice(self) -> str:
        """Voice key chosen by the user. Empty for jobs made before voices existed."""
        return self.voice_path.read_text(encoding="utf-8").strip() if self.voice_path.exists() else ""

    def images(self) -> list[Path]:
        """Images in reel order (001.jpg, 002.jpg, ...)."""
        return sorted(
            p for p in self.dir.iterdir()
            if p.suffix.lower().lstrip(".") in config.ALLOWED_EXTENSIONS
        )


def ensure_storage() -> None:
    config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    config.REELS_DIR.mkdir(parents=True, exist_ok=True)


def parse_job_id(raw) -> str | None:
    """Return a clean UUID string, or None if raw is not a real UUID."""
    try:
        return str(uuid.UUID(raw))
    except (ValueError, TypeError, AttributeError):
        return None


def create_job(job_id: str, text: str, uploads, voice: str = "") -> Job | None:
    """Save uploads (anything with .filename and .save(path)) as a new job.
    Returns None if no valid image was given."""
    job = Job(job_id)
    job.dir.mkdir(parents=True, exist_ok=True)

    saved = 0
    for upload in uploads:
        if not upload or not upload.filename or "." not in upload.filename:
            continue
        ext = upload.filename.rsplit(".", 1)[-1].lower()
        if ext not in config.ALLOWED_EXTENSIONS:
            continue
        saved += 1
        upload.save(job.dir / f"{saved:03d}.{ext}")

    if saved == 0:
        shutil.rmtree(job.dir, ignore_errors=True)
        return None

    job.text_path.write_text(text, encoding="utf-8")
    job.voice_path.write_text(voice, encoding="utf-8")
    set_status(job, "queued", 0, "Waiting in the queue...")
    job.ready_path.touch()  # written last: the worker never sees a half-saved job
    return job


# ---------- progress ----------

def set_status(job: Job, state: str, percent: int, message: str = "") -> None:
    """state: queued | processing | done | failed. Written by the worker, read by the web app."""
    data = {"state": state, "percent": int(percent), "message": message}
    tmp = job.dir / "status.json.tmp"
    tmp.write_text(json.dumps(data), encoding="utf-8")
    for _ in range(20):
        try:
            os.replace(tmp, job.status_path)  # atomic: a reader never sees half a file
            return
        except PermissionError:  # Windows: the web app is reading the file right now
            time.sleep(0.05)


def get_status(job_id: str) -> dict | None:
    """Status dict for a job, or None if the job does not exist."""
    job = Job(job_id)
    if not job.dir.exists():
        return None
    for _ in range(3):
        try:
            return json.loads(job.status_path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            if job.output_path.exists():  # job made before progress existed
                return {"state": "done", "percent": 100, "message": "Your reel is ready!"}
            return {"state": "queued", "percent": 0, "message": "Waiting in the queue..."}
        except (OSError, ValueError):
            time.sleep(0.03)
    return {"state": "processing", "percent": 0, "message": "Working..."}


# ---------- queue ----------

def _read_lines(path: Path) -> set[str]:
    if not path.exists():
        return set()
    return {line.strip() for line in path.read_text().splitlines() if line.strip()}


def pending_jobs() -> list[Job]:
    finished = _read_lines(config.DONE_FILE) | _read_lines(config.FAILED_FILE)
    return [
        Job(p.name) for p in config.UPLOAD_DIR.iterdir()
        if p.name not in finished and (p / "READY").exists()
    ]


def mark_done(job: Job) -> None:
    with open(config.DONE_FILE, "a") as f:
        f.write(job.id + "\n")


def mark_failed(job: Job) -> None:
    with open(config.FAILED_FILE, "a") as f:
        f.write(job.id + "\n")


def list_reels() -> list[str]:
    return [p.name for p in config.REELS_DIR.iterdir()]