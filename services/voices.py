"""Voice catalog. Pure data: the web app and the worker both import it.
To add a voice, add one line to VOICES. Nothing else changes."""

DEFAULT_VOICE = "adam"

# key (saved with the job)  ->  (label shown to the user, ElevenLabs voice ID)
VOICES = {
    "adam":    ("Adam - male (default)",         "pNInz6obpgDQGcFmaJgB"),
    "brian":   ("Brian - male, deep",            "nPczCjzI2devNBz1zQrb"),
    "george":  ("George - male, warm, British",  "JBFqnCBsd6RMkjVDRZzb"),
    "daniel":  ("Daniel - male, authoritative, British", "onwK4e9ZLuTAKqWW03F9"),
    "eric":    ("Eric - male, friendly",         "cjVigY5qzO86Huf0OWal"),
    "sarah":   ("Sarah - female, soft",          "EXAVITQu4vr4xnSDxMaL"),
    "jessica": ("Jessica - female, expressive",  "cgSgspJ2msm6clMCkdW9"),
    "matilda": ("Matilda - female, friendly",    "XrExE9yKIg1WjnnlVkGX"),
    "lily":    ("Lily - female, warm, British",  "pFZP5JQG7iQjIQuC4Bku"),
    "alice":   ("Alice - female, confident, British", "Xb7hH8MSUJpSbSDYk0k2"),
}


def choices() -> list[tuple[str, str]]:
    """(key, label) pairs for the voice drop-down."""
    return [(key, label) for key, (label, _) in VOICES.items()]


def normalize(key) -> str:
    """Return key if it is a known voice, otherwise the default voice."""
    return key if key in VOICES else DEFAULT_VOICE


def voice_id(key) -> str:
    """ElevenLabs voice ID for a key. Unknown or empty keys give the default voice."""
    return VOICES[normalize(key)][1]