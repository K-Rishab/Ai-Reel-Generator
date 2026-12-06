from flask import Flask, render_template, request
import uuid
import os

UPLOAD_FOLDER = 'user_uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50 MB max upload

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs("static/reels", exist_ok=True)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/create", methods=["GET", "POST"])
def create():
    myid = str(uuid.uuid4())
    if request.method == "POST":
        desc = request.form.get("text") or ""

        # Make sure the id from the form is a real UUID (blocks hacking attempts)
        try:
            rec_id = str(uuid.UUID(request.form.get("uuid")))
        except (ValueError, TypeError, AttributeError):
            return "Invalid request", 400

        folder = os.path.join(UPLOAD_FOLDER, rec_id)
        os.makedirs(folder, exist_ok=True)

        input_files = []
        for key in request.files:
            file = request.files[key]
            if not file or not file.filename:
                continue
            ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
            if ext not in ALLOWED_EXTENSIONS:
                continue
            name = f"{len(input_files) + 1:03d}.{ext}"  # 001.jpg, 002.png ...
            file.save(os.path.join(folder, name))
            input_files.append(name)

        if input_files:
            with open(os.path.join(folder, "desc.txt"), "w", encoding="utf-8") as f:
                f.write(desc)
            with open(os.path.join(folder, "input.txt"), "w") as f:
                for name in input_files:
                    f.write(f"file '{name}'\nduration 1\n")
            # READY file is written last, so the worker never reads half-saved folders
            open(os.path.join(folder, "READY"), "w").close()

    return render_template("create.html", myid=myid)


@app.route("/gallery")
def gallery():
    reels = os.listdir("static/reels")
    print(reels)
    return render_template("gallery.html", reels=reels)


if __name__ == "__main__":
    app.run(debug=True)  # fine on your own computer; set to False if you ever deploy it