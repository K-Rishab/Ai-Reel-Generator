"""Text -> speech. Only this file knows ElevenLabs exists."""
from pathlib import Path

from elevenlabs import VoiceSettings
from elevenlabs.client import ElevenLabs

import config
from services import voices

# VOICE_ID = "pNInz6obpgDQGcFmaJgB"  # Adam pre-made voice
MODEL_ID = "eleven_turbo_v2_5"


def synthesize(text: str, out_path: Path, voice: str = "") -> None:
    if not config.ELEVENLABS_API_KEY:
        raise RuntimeError("ELEVENLABS_API_KEY is not set (check your .env file)")

    client = ElevenLabs(api_key=config.ELEVENLABS_API_KEY)
    response = client.text_to_speech.convert(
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
    with open(out_path, "wb") as f:
        for chunk in response:
            if chunk:
                f.write(chunk)