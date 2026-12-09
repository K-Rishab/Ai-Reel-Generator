"""Catalog of reel effects. Pure data: the web app and the worker both import it.
To add an effect, add one line here. Nothing else changes."""

# key (sent by the browser)  ->  (label shown to the user, ffmpeg xfade name or None)
TRANSITIONS = {
    "fade":     ("Fade",           "fade"),
    "dissolve": ("Dissolve",       "dissolve"),
    "slide":    ("Slide",          "slideleft"),
    "wipe":     ("Wipe",           "wipeleft"),
    "circle":   ("Circle open",    "circleopen"),
    "dip":      ("Dip to black",   "fadeblack"),
    "none":     ("None (hard cut)", None),
}
DEFAULT_TRANSITION = "fade"

# key -> label. The motion itself is drawn in services/video_fx.py
MOTIONS = {
    "zoom_in":  "Slow zoom in",
    "zoom_out": "Slow zoom out",
    "pan":      "Slow pan",
    "mixed":    "Mixed (changes for each image)",
    "none":     "None (still images)",
}
DEFAULT_MOTION = "zoom_in"


def transition_choices() -> list[tuple[str, str]]:
    return [(key, label) for key, (label, _) in TRANSITIONS.items()]


def motion_choices() -> list[tuple[str, str]]:
    return list(MOTIONS.items())


def xfade_name(key) -> str | None:
    """ffmpeg transition name for a key. None means a hard cut."""
    return TRANSITIONS[key if key in TRANSITIONS else DEFAULT_TRANSITION][1]


def _is_on(value) -> bool:
    return value in (True, "on", "true", "1")


def normalize(transition, motion, captions, sync=False, focus=False) -> dict:
    """Turn raw form values into safe options. Unknown values become the defaults."""
    return {
        "transition": transition if transition in TRANSITIONS else DEFAULT_TRANSITION,
        "motion": motion if motion in MOTIONS else DEFAULT_MOTION,
        "captions": _is_on(captions),
        "sync": _is_on(sync),    # change each picture when its part of the story is spoken
        "focus": _is_on(focus),  # zoom toward faces
    }
