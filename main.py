"""Web app (entry point): routes only. Run with: python main.py"""
from flask import Flask, jsonify, render_template, request

import config
from core import jobs, progress, scriptwriting, submission
from services import script, voices

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = config.MAX_UPLOAD_BYTES
jobs.ensure_storage()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/create", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        try:
            job = submission.submit(
                text=request.form.get("text"),
                uploads=request.files.getlist("files"),
                voice=request.form.get("voice"),
            )
        except submission.InvalidSubmission as error:
            return jsonify(error=str(error)), 422
        return jsonify(job_id=job.id), 202

    return render_template(
        "create.html",
        voices=voices.choices(),
        default_voice=voices.DEFAULT_VOICE,
        tones=script.choices(),
        default_tone=script.DEFAULT_TONE,
        script_max_images=config.SCRIPT_MAX_IMAGES,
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
