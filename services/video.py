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


def _write_timeline_file(timeline: list[tuple[Path, float]], timeline_path: Path) -> None:
    # Names are relative: ffmpeg looks for the images next to this file
    with open(timeline_path, "w") as f:
        for image, seconds in timeline:
            f.write(f"file '{image.name}'\nduration {seconds}\n")
        f.write(f"file '{timeline[-1][0].name}'\n")  # last image repeated, or its duration is ignored


def _clock_to_seconds(text: str) -> float | None:
    """'00:00:03.500000' -> 3.5. Returns None for 'N/A' or negative values."""
    match = _CLOCK.match(text.strip())
    if not match:
        return None
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def run_ffmpeg(
    command: list[str],
    total_seconds: float,
    on_progress: Callable[[float], None] | None = None,
    cwd: Path | None = None,
) -> None:
    """Run ffmpeg. Calls on_progress(0.0 .. 1.0) while it works. Raises RuntimeError if it fails.
    `command` must start with "ffmpeg" and must not contain -progress or -loglevel."""
    full = [command[0], "-loglevel", "error", "-nostats", "-progress", "pipe:1", *command[1:]]
    # stderr goes into stdout, so one loop reads everything and the pipe cannot fill up
    process = subprocess.Popen(full, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=cwd)
    error_lines = []
    for line in process.stdout:
        line = line.strip()
        if line.startswith("out_time="):
            seconds = _clock_to_seconds(line[len("out_time="):])
            if seconds is not None and on_progress:
                on_progress(min(seconds / total_seconds, 1.0))
        elif line and not _PROGRESS_LINE.match(line):
            error_lines.append(line)
    if process.wait() != 0:
        raise RuntimeError("ffmpeg failed: " + " | ".join(error_lines[-5:]))


def render_reel(
    timeline: list[tuple[Path, float]],
    audio_path: Path,
    output_path: Path,
    on_progress: Callable[[float], None] | None = None,
) -> None:
    """timeline = [(image_path, seconds_to_show), ...]. All images must be in the same folder.
    on_progress(fraction) is called with 0.0 to 1.0 while ffmpeg works."""
    total = sum(seconds for _, seconds in timeline)
    timeline_path = timeline[0][0].parent / "timeline.txt"
    _write_timeline_file(timeline, timeline_path)

    command = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", str(timeline_path),
        "-i", str(audio_path),
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,"
               "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black",
        "-c:v", "libx264", "-c:a", "aac", "-shortest", "-r", "30", "-pix_fmt", "yuv420p",
        str(output_path),
    ]
    run_ffmpeg(command, total, on_progress)
