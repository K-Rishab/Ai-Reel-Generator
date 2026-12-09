"""Text + timings -> caption file. Knows nothing about ffmpeg, ElevenLabs or jobs."""
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Word:
    text: str
    start: float  # seconds
    end: float


@dataclass(frozen=True)
class Cue:
    text: str
    start: float
    end: float


def words_from_timings(timings: dict | None) -> list[Word]:
    """Words with times from what a voice engine returned: {"words": [[text, start, end], ...]}
    (free voice) or {"characters": ..., "starts": ..., "ends": ...} (ElevenLabs). Empty list if none."""
    if not timings:
        return []
    if "words" in timings:
        return [Word(text, start, end) for text, start, end in timings["words"]]
    return words_from_alignment(timings)


def words_from_alignment(alignment: dict | None) -> list[Word]:
    """alignment = {"characters": [...], "starts": [...], "ends": [...]} (one entry per character)."""
    if not alignment:
        return []
    words, text, start, end = [], "", None, 0.0
    for char, char_start, char_end in zip(alignment["characters"], alignment["starts"], alignment["ends"]):
        if char.isspace():
            if text:
                words.append(Word(text, start, end))
            text, start = "", None
            continue
        if start is None:
            start = float(char_start)
        text += char
        end = float(char_end)
    if text:
        words.append(Word(text, start, end))
    return words


def words_estimated(text: str, total_seconds: float) -> list[Word]:
    """No timings from the voice service: share the time between words by their length."""
    tokens = text.split()
    if not tokens:
        return []
    weights = [len(token) + 1 for token in tokens]
    seconds_per_weight = total_seconds / sum(weights)
    words, clock = [], 0.0
    for token, weight in zip(tokens, weights):
        words.append(Word(token, clock, clock + weight * seconds_per_weight))
        clock += weight * seconds_per_weight
    return words


def build_cues(words: list[Word], max_words: int = 4, max_chars: int = 24) -> list[Cue]:
    """Group words into short captions: a new caption starts after a sentence end,
    after max_words words, or when the line would be longer than max_chars."""
    cues, group = [], []

    def flush():
        if group:
            cues.append(Cue(" ".join(w.text for w in group), group[0].start, group[-1].end))
            group.clear()

    for word in words:
        if group and len(" ".join(w.text for w in group + [word])) > max_chars:
            flush()
        group.append(word)
        if len(group) >= max_words or re.search(r"[.!?,;:।]$", word.text):
            flush()
    flush()
    return cues


def _ass_time(seconds: float) -> str:
    centis = int(round(max(0.0, seconds) * 100))
    return f"{centis // 360000}:{centis // 6000 % 60:02d}:{centis // 100 % 60:02d}.{centis % 100:02d}"


def _ass_text(text: str) -> str:
    return text.replace("\\", "").replace("{", "(").replace("}", ")").replace("\n", " ")


def write_ass(cues: list[Cue], path: Path, width: int = 1080, height: int = 1920) -> None:
    """Write an ASS subtitle file: big bold white text with a black outline, above the
    bottom area that social apps cover with buttons."""
    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {width}",
        f"PlayResY: {height}",
        "WrapStyle: 0",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
        "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Default,Arial,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,"
        "-1,0,0,0,100,100,0,0,1,6,2,2,80,80,420,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for cue in cues:
        end = max(cue.end, cue.start + 0.3)  # never flash a caption for less than 0.3 s
        lines.append(f"Dialogue: 0,{_ass_time(cue.start)},{_ass_time(end)},Default,,0,0,0,,{_ass_text(cue.text)}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
