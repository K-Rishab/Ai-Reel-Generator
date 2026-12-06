"""Worker: turns pending jobs into reels. Run with: python generate_process.py"""
import time

import config
import storage
from services import tts, video

VOICE_DONE_PERCENT = 40  # voice = 0-40%, video rendering = 40-99%, done = 100%


def process(job: storage.Job) -> None:
    """The pipeline. A new feature = a new step here."""
    storage.set_status(job, "processing", 5, "Generating the voice...")
    tts.synthesize(job.text(), job.audio_path, job.voice())

    storage.set_status(job, "processing", VOICE_DONE_PERCENT, "Creating the video...")
    last_percent = VOICE_DONE_PERCENT

    def on_render(fraction: float) -> None:
        nonlocal last_percent
        percent = VOICE_DONE_PERCENT + int(fraction * (99 - VOICE_DONE_PERCENT))
        if percent != last_percent:  # write to disk only when the number changes
            last_percent = percent
            storage.set_status(job, "processing", percent, "Creating the video...")

    video.render_reel(job.images(), job.audio_path, job.output_path, on_progress=on_render)


if __name__ == "__main__":
    storage.ensure_storage()
    while True:
        print("Processing queue...")
        for job in storage.pending_jobs():
            try:
                process(job)
                storage.set_status(job, "done", 100, "Your reel is ready!")
                storage.mark_done(job)
                print("DONE - ", job.id)
            except Exception as e:
                print("FAILED - ", job.id, e)
                storage.mark_failed(job)
                storage.set_status(job, "failed", 0, "Something went wrong while creating your reel. Please try again.")
        time.sleep(config.POLL_SECONDS)