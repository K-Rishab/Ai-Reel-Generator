"""The work queue: which jobs still need to be processed."""
from pathlib import Path

import config
from core.jobs import Job


def _read_lines(path: Path) -> set[str]:
    if not path.exists():
        return set()
    return {line.strip() for line in path.read_text().splitlines() if line.strip()}


def pending_jobs() -> list[Job]:
    finished = _read_lines(config.DONE_FILE) | _read_lines(config.FAILED_FILE)
    jobs = (Job(p.name) for p in config.UPLOAD_DIR.iterdir() if p.name not in finished)
    return [job for job in jobs if job.ready_path.exists()]


def mark_done(job: Job) -> None:
    with open(config.DONE_FILE, "a") as f:
        f.write(job.id + "\n")


def mark_failed(job: Job) -> None:
    with open(config.FAILED_FILE, "a") as f:
        f.write(job.id + "\n")
