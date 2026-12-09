"""Picks the right pipeline for a job. The worker only talks to this file."""
from core import ai_pipeline, pipeline
from core.jobs import Job

# job kind (saved in options.json by the page that made it) -> function that makes the reel
RUNNERS = {
    "basic": pipeline.run,
    "ai": ai_pipeline.run,
}


def run(job: Job) -> None:
    RUNNERS.get(job.kind, pipeline.run)(job)  # an unknown kind is treated as a basic reel
