"""Settings only. Every path and constant lives here, nowhere else."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "user_uploads"
REELS_DIR = BASE_DIR / "static" / "reels"
DONE_FILE = BASE_DIR / "done.txt"
FAILED_FILE = BASE_DIR / "failed.txt"

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}
MAX_UPLOAD_BYTES = 50 * 1024 * 1024  # 50 MB
POLL_SECONDS = 4

# .get() so the web app can start without the key; only the voice step needs it
ELEVENLABS_API_KEY = os.environ.get("ELEVENLABS_API_KEY")

# --- AI script writer (Gemini) ---
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.1-flash-lite")  # change in .env if Google renames it
SCRIPT_MAX_IMAGES = 10            # the AI looks at up to this many images
SCRIPT_MAX_IMAGE_BYTES = 2_000_000  # per image; the browser shrinks images before sending
SCRIPT_MAX_TOPIC_CHARS = 200
