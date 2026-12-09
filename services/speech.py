"""One door for text -> speech. Picks the engine from the voice key. Pipelines call only this file.
Engines are imported when used, so a free-only setup never loads the ElevenLabs library, and the reverse."""
from pathlib import Path

import config
from services import voices


def _engine(voice: str):
    """The module that speaks this voice. A paid voice without a key becomes the default free voice
    (never an error, and never a bill)."""
    if voices.is_free(voice):
        from services import free_voice
        return free_voice, voice
    if not config.ELEVENLABS_API_KEY:
        from services import free_voice
        return free_voice, voices.DEFAULT_FREE_VOICE
    from services import tts
    return tts, voice


def synthesize(text: str, out_path: Path, voice: str = "") -> None:
    engine, voice = _engine(voice)
    engine.synthesize(text, out_path, voice)


def synthesize_timed(text: str, out_path: Path, voice: str = "") -> dict | None:
    """Also returns when words are spoken (see captions.words_from_timings), or None if the engine gave none."""
    engine, voice = _engine(voice)
    return engine.synthesize_timed(text, out_path, voice)
