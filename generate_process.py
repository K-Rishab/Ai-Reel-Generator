"""Worker (entry point): turns pending jobs into reels. Run with: python generate_process.py"""
import time

import config
from core import jobqueue, jobs, pipelines, progress

if __name__ == "__main__":
    jobs.ensure_storage()
    while True:
        print("Processing queue...")
        for job in jobqueue.pending_jobs():
            try:
                pipelines.run(job)
                progress.set_status(job, progress.DONE, 100, "Your reel is ready!")
                jobqueue.mark_done(job)
                print("DONE - ", job.id)
            except Exception as e:
                print("FAILED - ", job.id, e)
                jobqueue.mark_failed(job)
                progress.set_status(job, progress.FAILED, 0,
                                    "Something went wrong while creating your reel. Please try again.")
        time.sleep(config.POLL_SECONDS)
