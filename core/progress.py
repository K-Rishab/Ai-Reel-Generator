"""Progress of a job. The worker writes it, the web app reads it.
The state names below are also used in static/js/job-progress.js."""
import json
import os
import time

from core.jobs import Job

QUEUED = "queued"
PROCESSING = "processing"
DONE = "done"
FAILED = "failed"


def set_status(job: Job, state: str, percent: int, message: str = "") -> None:
    data = {"state": state, "percent": int(percent), "message": message}
    tmp = job.status_path.with_suffix(".json.tmp")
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
                return {"state": DONE, "percent": 100, "message": "Your reel is ready!"}
            return {"state": QUEUED, "percent": 0, "message": "Waiting in the queue..."}
        except (OSError, ValueError):
            time.sleep(0.03)
    return {"state": PROCESSING, "percent": 0, "message": "Working..."}
