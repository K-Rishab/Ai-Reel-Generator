"""Web app: routes only. Run with: python main.py"""
import uuid

from flask import Flask, jsonify, render_template, request

import config
import storage
from services import voices

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = config.MAX_UPLOAD_BYTES
storage.ensure_storage()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/create", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        text = (request.form.get("text") or "").strip()
        if not text:
            return jsonify(error="Please enter the text for the voice."), 422
        job = storage.create_job(
            str(uuid.uuid4()),  # the server makes the ID; the browser never chooses it
            text=text,
            uploads=request.files.getlist("files"),
            voice=voices.normalize(request.form.get("voice")),
        )
        if job is None:
            return jsonify(error="Please add at least one image (PNG or JPG)."), 422
        return jsonify(job_id=job.id), 202

    return render_template("create.html", voices=voices.choices(), default_voice=voices.DEFAULT_VOICE)


@app.route("/status/<job_id>")
def status(job_id):
    clean_id = storage.parse_job_id(job_id)
    data = storage.get_status(clean_id) if clean_id else None
    if data is None:
        return jsonify(state="unknown"), 404
    return jsonify(data)


@app.route("/gallery")
def gallery():
    return render_template("gallery.html", reels=storage.list_reels())


if __name__ == "__main__":
    app.run(debug=True)  # fine on your own computer; set to False if you ever deploy it