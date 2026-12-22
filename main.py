"""Web app (entry point): routes only. Run with: python main.py"""
from flask import Flask, Response, abort, jsonify, render_template, request

import config
from core import ai_submission, demo_link, jobs, progress, scriptwriting, submission
from services import effects, focus, qrcode_png, script, voices

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = config.MAX_UPLOAD_BYTES
jobs.ensure_storage()


@app.route("/")
def home():
    return render_template("index.html", demo_url=demo_link.get_url())


@app.route("/qr.png")
def demo_qr():
    """QR code of the demo address. It exists only when run_demo.py started the app."""
    url = demo_link.get_url()
    if url is None:
        abort(404)
    response = Response(qrcode_png.png_bytes(url), mimetype="image/png")
    response.headers["Cache-Control"] = "no-store"  # the address changes on each demo run
    return response


def _has_elevenlabs() -> bool:
    return bool(config.ELEVENLABS_API_KEY)


def _voice_choices():
    """Paid voices are offered only when a key exists. Free voices are always offered."""
    return voices.choices(include_elevenlabs=_has_elevenlabs())


def _job_response(make_job):
    """Run make_job() and answer the browser: {job_id} with 202, or {error} with 422."""
    try:
        job = make_job()
    except submission.InvalidSubmission as error:
        return jsonify(error=str(error)), 422
    return jsonify(job_id=job.id), 202


@app.route("/create", methods=["GET", "POST"])
def create():
    """The basic reel page: images + text + voice."""
    if request.method == "POST":
        return _job_response(lambda: submission.submit(
            text=request.form.get("text"),
            uploads=request.files.getlist("files"),
            voice=request.form.get("voice"),
        ))
    return render_template("create.html", voices=_voice_choices(), default_voice=voices.default_key(_has_elevenlabs()))


@app.route("/ai-create", methods=["GET", "POST"])
def ai_create():
    """The AI reel page: script writer, transitions, motion, captions."""
    if request.method == "POST":
        return _job_response(lambda: ai_submission.submit(
            text=request.form.get("text"),
            uploads=request.files.getlist("files"),
            voice=request.form.get("voice"),
            transition=request.form.get("transition"),
            motion=request.form.get("motion"),
            captions=request.form.get("captions"),
            sync=request.form.get("sync"),
            focus=request.form.get("focus"),
        ))
    return render_template(
        "ai_create.html",
        voices=_voice_choices(),
        default_voice=voices.default_key(_has_elevenlabs()),
        tones=script.choices(),
        default_tone=script.DEFAULT_TONE,
        script_max_images=config.SCRIPT_MAX_IMAGES,
        transitions=effects.transition_choices(),
        default_transition=effects.DEFAULT_TRANSITION,
        motions=effects.motion_choices(),
        default_motion=effects.DEFAULT_MOTION,
        focus_available=focus.available(),
    )


# HTTP status for each kind of script error (see services/script.py)
_SCRIPT_ERROR_STATUS = {"busy": 429, "not_configured": 503, "blocked": 422, "failed": 502}


@app.route("/script", methods=["POST"])
def write_script():
    """The AI script writer. It never creates a job, so /create works as before."""
    try:
        text = scriptwriting.request_script(
            uploads=request.files.getlist("files"),
            tone=request.form.get("tone"),
            topic=request.form.get("topic"),
        )
    except submission.InvalidSubmission as error:
        return jsonify(error=str(error)), 422
    except script.ScriptError as error:
        return jsonify(error=str(error)), _SCRIPT_ERROR_STATUS.get(error.kind, 502)
    return jsonify(script=text)


@app.route("/status/<job_id>")
def status(job_id):
    clean_id = jobs.parse_job_id(job_id)
    data = progress.get_status(clean_id) if clean_id else None
    if data is None:
        return jsonify(state="unknown"), 404
    return jsonify(data)


@app.route("/gallery")
def gallery():
    return render_template("gallery.html", reels=jobs.list_reels())


if __name__ == "__main__":
    app.run(debug=True)  # fine on your own computer; set to False if you ever deploy it
