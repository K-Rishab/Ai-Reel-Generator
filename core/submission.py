"""Turns a user's upload into a job. All input rules live here, not in the web routes."""
import shutil
import uuid

import config
from core import progress
from core.jobs import Job
from services import voices


class InvalidSubmission(ValueError):
    """The user's input is not usable. str(error) is a message that is safe to show them."""


def submit(text, uploads, voice, options: dict | None = None) -> Job:
    """Validate and save a new job. `uploads` = anything with .filename and .save(path).
    `options` (optional) is saved with the job; the worker picks its pipeline from it."""
    text = (text or "").strip()
    if not text:
        raise InvalidSubmission("Please enter the text for the voice.")

    job = Job(str(uuid.uuid4()))  # the server makes the ID; the browser never chooses it
    job.dir.mkdir(parents=True)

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
        raise InvalidSubmission("Please add at least one image (PNG or JPG).")

    job.text_path.write_text(text, encoding="utf-8")
    job.voice_path.write_text(voices.normalize(voice), encoding="utf-8")
    if options:
        job.save_options(options)
    progress.set_status(job, progress.QUEUED, 0, "Waiting in the queue...")
    job.ready_path.touch()  # written last: the worker never sees a half-saved job
    return job
