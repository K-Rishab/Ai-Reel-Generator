"""Job folders on disk. This is the ONLY file that knows what is inside a job folder."""
import json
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
        self.options_path = self.dir / "options.json"    # AI reels only: transition, motion, captions
        self.timings_path = self.dir / "timings.json"    # AI reels only: when each letter is spoken
        self.captions_path = self.dir / "captions.ass"   # AI reels only: the subtitle file
        self.ready_path = self.dir / "READY"
        self.status_path = self.dir / "status.json"
        self.output_path = config.REELS_DIR / f"{job_id}.mp4"

    def text(self) -> str:
        return self.text_path.read_text(encoding="utf-8")

    def voice(self) -> str:
        """Voice key chosen by the user. Empty for jobs made before voices existed."""
        return self.voice_path.read_text(encoding="utf-8").strip() if self.voice_path.exists() else ""

    def options(self) -> dict:
        """Extra settings chosen on the AI page. Empty for basic reels."""
        try:
            return json.loads(self.options_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def save_options(self, options: dict) -> None:
        self.options_path.write_text(json.dumps(options), encoding="utf-8")

    @property
    def kind(self) -> str:
        """"basic" or "ai". Jobs made before the AI page existed have no options, so they are basic."""
        return self.options().get("kind", "basic")

    def timings(self) -> dict | None:
        """Per-letter times saved by the voice step, or None if the voice had none."""
        try:
            return json.loads(self.timings_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None

    def save_timings(self, timings: dict) -> None:
        self.timings_path.write_text(json.dumps(timings), encoding="utf-8")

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
