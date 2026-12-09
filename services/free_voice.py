"""Free text -> speech (edge-tts). No key, no account. Only this file knows edge-tts exists.
It needs the internet. It returns the time of every word, so captions and story sync stay exact."""
import asyncio
import time
from pathlib import Path

from services import voices

TIMEOUT_SECONDS = 90
ATTEMPTS = 2            # the free service sometimes fails once; try again before giving up
_MIN_WORD_SHARE = 0.8   # if fewer words than this share get a time, the timings are not trusted


def _download(text: str, voice_name: str) -> tuple[bytes, list[tuple[str, float, float]]]:
    """(mp3 bytes, [(word, start, end), ...]) from the service."""
    import edge_tts  # imported here: the web app never needs it

    async def stream():
        audio, marks = bytearray(), []
        communicate = edge_tts.Communicate(text, voice_name, boundary="WordBoundary")
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio += chunk["data"]
            elif chunk["type"] == "WordBoundary":
                start = chunk["offset"] / 10_000_000          # the service counts in 100-nanosecond steps
                marks.append((chunk["text"], start, start + chunk["duration"] / 10_000_000))
        return bytes(audio), marks

    return asyncio.run(asyncio.wait_for(stream(), TIMEOUT_SECONDS))


def _with_punctuation(text: str, marks: list[tuple[str, float, float]]) -> list[list]:
    """The service sends 'there' for 'there.'. Put the punctuation back, so captions and story sync can
    break at sentence ends. A word that cannot be found in the text is kept as sent."""
    words, position = [], 0
    for word, start, end in marks:
        found = text.find(word, position)
        if found >= 0:
            begin, stop = found, found + len(word)
            while begin > position and not text[begin - 1].isspace():
                begin -= 1                                       # an opening quote or bracket stuck to the word
            while stop < len(text) and not text[stop].isspace():
                stop += 1                                        # a full stop, comma or quote stuck to the word
            word, position = text[begin:stop], stop
        words.append([word, round(start, 3), round(end, 3)])
    return words


def synthesize_timed(text: str, out_path: Path, voice: str = "") -> dict | None:
    """Write the voice file. Returns {"words": [[word, start, end], ...]}, or None if the timings look wrong
    (the caller then spreads the words over the audio length). Raises if no audio could be made."""
    name = voices.free_name(voice)
    last_error = None
    for attempt in range(ATTEMPTS):
        try:
            audio, marks = _download(text, name)
            if not audio:
                raise RuntimeError("the free voice sent no audio")
            break
        except Exception as error:
            last_error = error
            print(f"FREE VOICE - attempt {attempt + 1} failed:", type(error).__name__, str(error)[:200])
            if attempt + 1 < ATTEMPTS:
                time.sleep(1.5)
    else:
        raise RuntimeError(f"The free voice failed ({type(last_error).__name__}). Check your internet and try again.") from last_error

    with open(out_path, "wb") as file:
        file.write(audio)
    words = _with_punctuation(text, marks)
    if len(words) < _MIN_WORD_SHARE * len(text.split()):
        return None
    return {"words": words}


def synthesize(text: str, out_path: Path, voice: str = "") -> None:
    synthesize_timed(text, out_path, voice)
