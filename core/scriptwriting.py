"""Rules for an AI script request, then the call to the script service.
The web route only calls request_script()."""
import config
from core.submission import InvalidSubmission
from services import script

_SIGNATURES = {b"\xff\xd8\xff": "image/jpeg", b"\x89PNG\r\n\x1a\n": "image/png"}


def _mime_type(data: bytes) -> str | None:
    """Look at the first bytes of the file, not at its name, to find the image type."""
    for signature, mime_type in _SIGNATURES.items():
        if data.startswith(signature):
            return mime_type
    return None


def request_script(uploads, tone, topic) -> str:
    """uploads = anything with .filename and .read(). Raises InvalidSubmission or script.ScriptError."""
    images = []
    for upload in uploads:
        if not upload or not upload.filename:
            continue
        data = upload.read(config.SCRIPT_MAX_IMAGE_BYTES + 1)
        if len(data) > config.SCRIPT_MAX_IMAGE_BYTES:
            raise InvalidSubmission("One image is too large for the AI script.")
        mime_type = _mime_type(data)
        if mime_type is None:
            raise InvalidSubmission("Please use PNG or JPG images only.")
        images.append((data, mime_type))

    if not images:
        raise InvalidSubmission("Please select at least one image first.")
    if len(images) > config.SCRIPT_MAX_IMAGES:
        raise InvalidSubmission(f"The AI can look at up to {config.SCRIPT_MAX_IMAGES} images.")

    topic = (topic or "").strip()[: config.SCRIPT_MAX_TOPIC_CHARS]
    return script.write_script(images, tone, topic)
