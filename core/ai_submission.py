"""Input rules for the AI reel page. It adds the AI options and then uses the normal submission."""
from core import submission
from core.jobs import Job
from services import effects


def submit(text, uploads, voice, transition, motion, captions, sync=False, focus=False) -> Job:
    options = effects.normalize(transition, motion, captions, sync, focus)
    options["kind"] = "ai"
    return submission.submit(text, uploads, voice, options=options)
