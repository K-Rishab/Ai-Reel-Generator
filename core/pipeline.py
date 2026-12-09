"""The steps that turn a job into a reel.
To add a feature: write a function, add one Step to STEPS. The progress bar adjusts by itself."""
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from core import progress
from core.jobs import Job
from services import speech, video

Report = Callable[[float], None]  # a step calls report(0.0 .. 1.0) to say how far it is


@dataclass(frozen=True)
class Step:
    message: str  # shown to the user while the step runs
    weight: int   # this step's share of the progress bar
    run: Callable[[Job, Report], None]


def plan_timeline(images: list[Path], total_seconds: float) -> list[tuple[Path, float]]:
    """Decide how long each image is shown. Today: equal shares of the audio length."""
    seconds_each = round(total_seconds / len(images), 3)
    return [(image, seconds_each) for image in images]


def _make_voice(job: Job, report: Report) -> None:
    speech.synthesize(job.text(), job.audio_path, job.voice())


def _render_video(job: Job, report: Report) -> None:
    timeline = plan_timeline(job.images(), video.audio_duration(job.audio_path))
    video.render_reel(timeline, job.audio_path, job.output_path, on_progress=report)


STEPS = [
    Step("Generating the voice...", weight=40, run=_make_voice),
    Step("Creating the video...", weight=60, run=_render_video),
]


def run_steps(job: Job, steps: list[Step]) -> None:
    """Run the steps one by one. Raises if a step fails. Progress goes up to 99%; the caller sets 100%.
    Shared by every kind of reel (basic and AI)."""
    total_weight = sum(step.weight for step in steps)
    weight_before = 0
    last_written = None

    for step in steps:
        def report(fraction: float, step=step, before=weight_before) -> None:
            nonlocal last_written
            percent = min(99, int(100 * (before + step.weight * fraction) / total_weight))
            if (percent, step.message) != last_written:  # write to disk only when something changed
                last_written = (percent, step.message)
                progress.set_status(job, progress.PROCESSING, percent, step.message)

        report(0.0)
        step.run(job, report)
        weight_before += step.weight


def run(job: Job) -> None:
    """The basic reel."""
    run_steps(job, STEPS)
