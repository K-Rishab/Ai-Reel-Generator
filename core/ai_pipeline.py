"""The steps that turn an AI reel job into a video: timed voice, captions, then animated video.
The basic reel (core/pipeline.py) is untouched. To add an AI feature: write a function, add a Step."""
from core import pipeline
from core.jobs import Job
from core.pipeline import Report, Step
from services import captions, effects, focus, speech, storysync, video, video_fx


def _make_voice(job: Job, report: Report) -> None:
    timings = speech.synthesize_timed(job.text(), job.audio_path, job.voice())
    if timings:
        job.save_timings(timings)


def _timed_words(job: Job) -> list[captions.Word]:
    """Every word with its time. If the voice gave no timings, spread the words over the audio length."""
    timings = job.timings()
    words = captions.words_from_timings(timings)
    return words or captions.words_estimated(job.text(), video.audio_duration(job.audio_path))


def _make_captions(job: Job, report: Report) -> None:
    cues = captions.build_cues(_timed_words(job))
    if cues:
        captions.write_ass(cues, job.captions_path)


def _make_timeline(job: Job, seconds: float) -> list:
    """Equal time for each picture, or (if the user asked) each picture changes with the story."""
    images = job.images()
    if job.options().get("sync"):
        durations = storysync.plan_durations(_timed_words(job), len(images), seconds)
        if durations:
            return list(zip(images, durations))
    return pipeline.plan_timeline(images, seconds)


def _face_points(job: Job) -> list | None:
    """For each picture, the point to zoom toward (a face), or None. None for all = no face search."""
    if not job.options().get("focus") or not focus.available():
        return None
    points = []
    for image in job.images():
        face = focus.find_face(image)
        points.append(video_fx.frame_point(face.x, face.y, face.width, face.height) if face else None)
    return points


def _render_video(job: Job, report: Report) -> None:
    options = job.options()
    seconds = video.audio_duration(job.audio_path)
    timeline = _make_timeline(job, seconds)
    video_fx.render_effects_reel(
        timeline, job.audio_path, job.output_path, seconds,
        transition=effects.xfade_name(options.get("transition")),
        motion=options.get("motion", effects.DEFAULT_MOTION),
        captions_path=job.captions_path if job.captions_path.exists() else None,
        on_progress=report,
        focus=_face_points(job),
    )


def steps_for(job: Job) -> list[Step]:
    """The captions step is only there when the user asked for captions."""
    steps = [Step("Generating the voice...", weight=35, run=_make_voice)]
    if job.options().get("captions"):
        steps.append(Step("Writing the captions...", weight=5, run=_make_captions))
    steps.append(Step("Animating the video...", weight=60, run=_render_video))
    return steps


def run(job: Job) -> None:
    pipeline.run_steps(job, steps_for(job))
