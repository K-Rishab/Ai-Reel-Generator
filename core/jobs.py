"""Job folders on disk. This is the ONLY file that knows what is inside a job folder."""
import uuid
from pathlib import Path

import config


class Job:
    """One reel request. Each job lives in its own folder: user_uploads/<id>/"""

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


def list_reels() -> list[str]:
    return [p.name for p in config.REELS_DIR.iterdir()]
