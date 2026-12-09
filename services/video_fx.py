"""Images + audio -> mp4 with motion, transitions and captions. Only ffmpeg knowledge, no app logic.
Basic reels use services/video.py. This file is only for the AI reels."""
from pathlib import Path
from typing import Callable

from services.video import run_ffmpeg

FPS = 30
WIDTH, HEIGHT = 1080, 1920
ZOOM = 0.15  # how much the picture grows or moves during one image (15%)
MAX_TRANSITION_SECONDS = 0.6

# Motions that cycle for "pan" and "mixed" (see _motion_for)
_PAN_CYCLE = ["pan_right", "pan_left"]
_MIXED_CYCLE = ["zoom_in", "pan_right", "zoom_out", "pan_left"]


def _motion_for(index: int, motion: str) -> str:
    if motion == "pan":
        return _PAN_CYCLE[index % len(_PAN_CYCLE)]
    if motion == "mixed":
        return _MIXED_CYCLE[index % len(_MIXED_CYCLE)]
    return motion  # zoom_in, zoom_out or none


def frame_point(x: float, y: float, image_width: int, image_height: int) -> tuple[float, float]:
    """A point in a picture (0..1 across, 0..1 down) -> where it lands in the finished frame (0..1).
    The picture is fitted inside the frame and centred, so black bars (blurred) can be above or beside it."""
    scale = min(WIDTH / image_width, HEIGHT / image_height)
    fitted_width, fitted_height = image_width * scale, image_height * scale
    return ((WIDTH - fitted_width) / 2 + x * fitted_width) / WIDTH, ((HEIGHT - fitted_height) / 2 + y * fitted_height) / HEIGHT


def _aim(point: float, size: str) -> str:
    """ffmpeg expression: a zoom window centred on `point` (0..1) that stays inside the picture."""
    return f"'max(0,min({size}-{size}/zoom,{point:.4f}*{size}-{size}/zoom/2))'"


def _zoompan(motion: str, frames: int, focus: tuple[float, float] | None = None) -> str:
    """ffmpeg zoompan filter for one image. `on` is the number of the output frame.
    `focus` = (x, y) in the finished frame, 0..1. The zoom moves toward it instead of the centre."""
    centre_x, centre_y = "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"
    if focus:
        centre_x, centre_y = _aim(focus[0], "iw"), _aim(focus[1], "ih")
    progress = f"on/{frames}"
    if motion == "zoom_in":
        z, x, y = f"1+{ZOOM}*{progress}", centre_x, centre_y
    elif motion == "zoom_out":
        z, x, y = f"1+{ZOOM}-{ZOOM}*{progress}", centre_x, centre_y
    elif motion == "pan_right":
        z, x, y = f"1+{ZOOM}", f"(iw-iw/zoom)*{progress}", centre_y
    elif motion == "pan_left":
        z, x, y = f"1+{ZOOM}", f"(iw-iw/zoom)*(1-{progress})", centre_y
    else:  # none: a still image
        z, x, y = "1", centre_x, centre_y
    return f"zoompan=z={z}:x={x}:y={y}:d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS}"


def _image_chain(input_index: int, motion: str, frames: int, label: str, focus=None) -> str:
    """Filters for one image: blurred background fill, motion, then a common format."""
    fit = f"{WIDTH}:{HEIGHT}:force_original_aspect_ratio"
    return (
        f"[{input_index}:v]split=2[bg{label}][fg{label}];"
        f"[bg{label}]scale={fit}=increase,crop={WIDTH}:{HEIGHT},boxblur=20:2[b{label}];"
        f"[fg{label}]scale={fit}=decrease[f{label}];"
        f"[b{label}][f{label}]overlay=(W-w)/2:(H-h)/2,"
        f"scale={WIDTH * 2}:{HEIGHT * 2},setsar=1,"  # 2x size, so the zoom does not shake
        f"{_zoompan(motion, frames, focus)},format=yuv420p,setsar=1[v{label}]"
    )


def plan_clips(timeline: list[tuple[Path, float]], transition: str | None) -> tuple[list[int], float]:
    """Returns (frames per clip, transition seconds). Each clip is a little longer than its time on
    screen, because the transitions overlap the clips. The total length stays the audio length."""
    count = len(timeline)
    seconds = 0.0
    if transition and count > 1:
        seconds = min(MAX_TRANSITION_SECONDS, 0.4 * min(shown for _, shown in timeline))
    extra = seconds * (count - 1) / count
    frames = [max(2, round((shown + extra) * FPS)) for _, shown in timeline]
    return frames, seconds


def build_filter_graph(
    timeline: list[tuple[Path, float]],
    transition: str | None,
    motion: str,
    captions_file: str | None,
    focus: list[tuple[float, float] | None] | None = None,
) -> str:
    """`focus` (optional) has one entry per image: a point in the frame to zoom toward, or None."""
    frames, overlap = plan_clips(timeline, transition)
    focus = focus or [None] * len(timeline)
    parts = [
        _image_chain(i, _motion_for(i, motion), frames[i], str(i), focus[i])
        for i in range(len(timeline))
    ]
    last = "v0"
    if len(timeline) > 1 and transition:
        elapsed = 0.0
        for i in range(1, len(timeline)):
            elapsed += frames[i - 1] / FPS
            offset = elapsed - i * overlap
            out = f"x{i}"
            parts.append(
                f"[{last}][v{i}]xfade=transition={transition}:duration={overlap:.3f}:offset={offset:.3f}[{out}]"
            )
            last = out
    elif len(timeline) > 1:
        joined = "".join(f"[v{i}]" for i in range(len(timeline)))
        parts.append(f"{joined}concat=n={len(timeline)}:v=1:a=0[cat]")
        last = "cat"
    if captions_file:
        parts.append(f"[{last}]subtitles={captions_file}[vout]")
    else:
        parts.append(f"[{last}]null[vout]")
    return ";".join(parts)


def render_effects_reel(
    timeline: list[tuple[Path, float]],
    audio_path: Path,
    output_path: Path,
    audio_seconds: float,
    transition: str | None = "fade",
    motion: str = "zoom_in",
    captions_path: Path | None = None,
    on_progress: Callable[[float], None] | None = None,
    focus: list[tuple[float, float] | None] | None = None,
) -> None:
    """timeline = [(image_path, seconds_on_screen), ...]. The images, the audio and the captions file
    must be in the same folder. `transition` is an ffmpeg xfade name or None. `motion` is one of
    zoom_in, zoom_out, pan, mixed, none."""
    folder = audio_path.parent
    names = [image.name for image, _ in timeline]
    # ffmpeg runs inside the folder, so every name is short and relative (no drive letters to escape)
    graph = build_filter_graph(timeline, transition, motion, captions_path.name if captions_path else None, focus)
    command = ["ffmpeg", "-y"]
    for name in names:
        command += ["-i", name]
    command += ["-i", audio_path.name]
    command += [
        "-filter_complex", graph,
        "-map", "[vout]", "-map", f"{len(names)}:a",
        "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-shortest", "-movflags", "+faststart",
        str(output_path.resolve()),
    ]
    run_ffmpeg(command, audio_seconds, on_progress, cwd=folder)
