"""Finds a face in a photo, so the zoom can move toward it. Free and offline (OpenCV, no AI service).
Knows nothing about ffmpeg, jobs or the web app. OpenCV is loaded only when a face is searched for."""
import importlib.util
from dataclasses import dataclass
from pathlib import Path

_CASCADE = "haarcascade_frontalface_alt2.xml"  # face finder that ships inside OpenCV 4
_SEARCH_SIDE = 800                              # photos are shrunk to this size first, for speed


@dataclass(frozen=True)
class Focus:
    x: float       # centre of the face, 0..1 across the photo
    y: float       # centre of the face, 0..1 down the photo
    width: int     # photo size in pixels
    height: int


def _cascade_file() -> Path | None:
    """Where OpenCV keeps the face finder. Looks on disk only: the web app can ask this without loading OpenCV.
    OpenCV 5 no longer ships the file, so this is None there."""
    spec = importlib.util.find_spec("cv2")
    if spec is None or not spec.origin:
        return None
    path = Path(spec.origin).parent / "data" / _CASCADE
    return path if path.exists() else None


def available() -> bool:
    return _cascade_file() is not None


def find_face(image_path: Path) -> Focus | None:
    """The biggest face in the photo, or None (no face, no OpenCV, or an unreadable file)."""
    cascade_file = _cascade_file()
    if cascade_file is None:
        return None
    try:
        import cv2
        import numpy as np

        photo = cv2.imdecode(np.fromfile(str(image_path), dtype=np.uint8), cv2.IMREAD_COLOR)
        if photo is None:
            return None
        height, width = photo.shape[:2]
        scale = min(1.0, _SEARCH_SIDE / max(width, height))
        small = cv2.cvtColor(cv2.resize(photo, None, fx=scale, fy=scale), cv2.COLOR_BGR2GRAY)
        smallest_face = max(24, int(0.06 * min(small.shape)))
        faces = cv2.CascadeClassifier(str(cascade_file)).detectMultiScale(
            small, scaleFactor=1.1, minNeighbors=5, minSize=(smallest_face, smallest_face)
        )
        if len(faces) == 0:
            return None
        x, y, w, h = max(faces, key=lambda face: face[2] * face[3])
        return Focus(float((x + w / 2) / small.shape[1]), float((y + h / 2) / small.shape[0]), int(width), int(height))
    except Exception as error:  # a face search must never stop a reel
        print("FOCUS - face search failed:", type(error).__name__, error)
        return None
