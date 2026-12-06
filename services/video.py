"""Images + audio -> mp4. Only this file knows ffmpeg exists."""
import re
import subprocess
from pathlib import Path
from typing import Callable

_CLOCK = re.compile(r"^(\d+):(\d+):(\d+(?:\.\d+)?)$")
_PROGRESS_LINE = re.compile(r"^[A-Za-z_0-9]+=")


def audio_duration(audio_path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)],
        capture_output=True, text=True, check=True,
    )
    return float(result.stdout.strip())


def _write_timeline(images: list[Path], seconds_each: float, timeline_path: Path) -> None:
    # Names are relative: ffmpeg resolves them next to the timeline file
    with open(timeline_path, "w") as f:
        for img in images:
            f.write(f"file '{img.name}'\nduration {seconds_each}\n")
        f.write(f"file '{images[-1].name}'\n")  # last image repeated, or its duration is ignored


def _clock_to_seconds(text: str) -> float | None:
    """'00:00:03.500000' -> 3.5. Returns None for 'N/A' or negative values."""
    match = _CLOCK.match(text.strip())
    if not match:
        return None
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def render_reel(
    images: list[Path],
    audio_path: Path,
    output_path: Path,
    on_progress: Callable[[float], None] | None = None,
) -> None:
    """Show the images in order, each for an equal share of the audio length.
    on_progress(fraction) is called with a number from 0.0 to 1.0 while ffmpeg works."""
    total = audio_duration(audio_path)
    timeline_path = images[0].parent / "timeline.txt"
    _write_timeline(images, round(total / len(images), 3), timeline_path)

    command = [
        "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-progress", "pipe:1",
        "-f", "concat", "-safe", "0", "-i", str(timeline_path),
        "-i", str(audio_path),
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,"
               "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black",
        "-c:v", "libx264", "-c:a", "aac", "-shortest", "-r", "30", "-pix_fmt", "yuv420p",
        str(output_path),
    ]
    # stderr goes into stdout, so one loop reads everything and the pipe cannot fill up
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    error_lines = []
    for line in process.stdout:
        line = line.strip()
        if line.startswith("out_time="):
            seconds = _clock_to_seconds(line[len("out_time="):])
            if seconds is not None and on_progress:
                on_progress(min(seconds / total, 1.0))
        elif line and not _PROGRESS_LINE.match(line):
            error_lines.append(line)
    if process.wait() != 0:
        raise RuntimeError("ffmpeg failed: " + " | ".join(error_lines[-5:]))