"""Voice catalog. Pure data: the web app and the worker both import it.
To add a voice, add one line to VOICES (ElevenLabs, needs a key) or FREE_VOICES (free, no key).
Nothing else changes."""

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

# key  ->  (label, Microsoft voice name). Free: no key, no account (edge-tts).
FREE_VOICES = {
    "free-aria":    ("Aria - female, clear (free)",            "en-US-AriaNeural"),
    "free-jenny":   ("Jenny - female, friendly (free)",        "en-US-JennyNeural"),
    "free-guy":     ("Guy - male, casual (free)",              "en-US-GuyNeural"),
    "free-sonia":   ("Sonia - female, British (free)",         "en-GB-SoniaNeural"),
    "free-ryan":    ("Ryan - male, British (free)",            "en-GB-RyanNeural"),
    "free-neerja":  ("Neerja - female, Indian English (free)", "en-IN-NeerjaNeural"),
    "free-prabhat": ("Prabhat - male, Indian English (free)",  "en-IN-PrabhatNeural"),
    "free-swara":   ("Swara - female, Hindi (free)",           "hi-IN-SwaraNeural"),
    "free-madhur":  ("Madhur - male, Hindi (free)",            "hi-IN-MadhurNeural"),
}
DEFAULT_FREE_VOICE = "free-aria"


def choices(include_elevenlabs: bool = True) -> list[tuple[str, str]]:
    """(key, label) pairs for the voice drop-down. ElevenLabs voices are listed first, and only when asked for
    (the caller knows if a key exists). Free voices are always listed."""
    paid = [(key, label) for key, (label, _) in VOICES.items()] if include_elevenlabs else []
    free = [(key, label) for key, (label, _) in FREE_VOICES.items()]
    return paid + free


def default_key(include_elevenlabs: bool = True) -> str:
    return DEFAULT_VOICE if include_elevenlabs else DEFAULT_FREE_VOICE


def normalize(key) -> str:
    """Return key if it is a known voice, otherwise the default voice."""
    return key if key in VOICES or key in FREE_VOICES else DEFAULT_VOICE


def is_free(key) -> bool:
    return key in FREE_VOICES


def voice_id(key) -> str:
    """ElevenLabs voice ID for a key. Unknown, empty or free keys give the default ElevenLabs voice."""
    return VOICES[key if key in VOICES else DEFAULT_VOICE][1]


def free_name(key) -> str:
    """Microsoft voice name for a free key. Unknown keys give the default free voice."""
    return FREE_VOICES[key if key in FREE_VOICES else DEFAULT_FREE_VOICE][1]
