"""Text -> speech. Only this file knows ElevenLabs exists."""
import base64
from pathlib import Path

from elevenlabs import VoiceSettings
from elevenlabs.client import ElevenLabs

import config
from services import voices

MODEL_ID = "eleven_turbo_v2_5"


def _client() -> ElevenLabs:
    if not config.ELEVENLABS_API_KEY:
        raise RuntimeError("ELEVENLABS_API_KEY is not set (check your .env file)")
    return ElevenLabs(api_key=config.ELEVENLABS_API_KEY)


def _request(text: str, voice: str) -> dict:
    return dict(
        voice_id=voices.voice_id(voice),
        output_format="mp3_22050_32",
        text=text,
        model_id=MODEL_ID,
        voice_settings=VoiceSettings(
            stability=0.0,
            similarity_boost=1.0,
            style=0.0,
            use_speaker_boost=True,
            speed=1.0,
        ),
    )


def synthesize(text: str, out_path: Path, voice: str = "") -> None:
    response = _client().text_to_speech.convert(**_request(text, voice))
    with open(out_path, "wb") as f:
        for chunk in response:
            if chunk:
                f.write(chunk)


def synthesize_timed(text: str, out_path: Path, voice: str = "") -> dict | None:
    """Like synthesize(), and also returns when each character is spoken:
    {"characters": [...], "starts": [...], "ends": [...]}. Returns None if the service gave no
    timings. The audio file is written in both cases."""
    client = _client()
    try:
        response = client.text_to_speech.convert_with_timestamps(**_request(text, voice))
        alignment = response.alignment
        audio = base64.b64decode(response.audio_base_64)
        with open(out_path, "wb") as f:
            f.write(audio)
        if alignment is None:
            return None
        return {
            "characters": list(alignment.characters),
            "starts": list(alignment.character_start_times_seconds),
            "ends": list(alignment.character_end_times_seconds),
        }
    except Exception as error:  # the timed call failed: use the normal call, captions will be estimated
        print("TTS - timed call failed, using the normal call:", type(error).__name__, str(error)[:200])
        synthesize(text, out_path, voice)
        return None
