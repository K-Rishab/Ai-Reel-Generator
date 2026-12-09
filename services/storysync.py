"""Decides how long each picture is shown, so a picture changes when its part of the story is spoken.
Pure logic over timed words. It knows nothing about ffmpeg, files or jobs."""
from services.captions import Word

_BREAK_MARKS = ".!?,;:।"  # । is the Hindi full stop
MIN_SECONDS = 1.5               # shortest time for one picture (shrinks for very short voices)
_OFF_PUNCTUATION_PENALTY = 0.4  # fallback only: a cut inside a phrase costs 0.4 of an equal share


def _choose_cuts(words: list[Word], image_count: int, total_seconds: float, punctuation_only: bool) -> list[float] | None:
    """Times (seconds) where the picture changes. Each cut is the best gap between two words.
    With punctuation_only, a cut may only follow . ! ? , ; : (the story parts stay whole)."""
    share = total_seconds / image_count
    shortest = min(MIN_SECONDS, 0.5 * share)
    gaps = [((a.end + b.start) / 2, a.text[-1] in _BREAK_MARKS) for a, b in zip(words, words[1:])]

    cuts, previous = [], 0.0
    for k in range(1, image_count):
        low = previous + shortest
        high = total_seconds - (image_count - k) * shortest
        target = k * share
        best, best_cost = None, None
        for time, is_break in gaps:
            if not low <= time <= high or (punctuation_only and not is_break):
                continue
            cost = abs(time - target) + (0 if is_break else _OFF_PUNCTUATION_PENALTY * share)
            if best_cost is None or cost < best_cost:
                best, best_cost = time, cost
        if best is None:
            return None
        cuts.append(best)
        previous = best
    return cuts


def plan_durations(words: list[Word], image_count: int, total_seconds: float) -> list[float] | None:
    """Seconds for each picture, in order. The list adds up to total_seconds.
    Returns None when there is nothing to sync (one picture, no words, no room). The caller then uses equal shares."""
    if image_count < 2 or len(words) < image_count or total_seconds <= 0:
        return None
    cuts = _choose_cuts(words, image_count, total_seconds, punctuation_only=True)
    if cuts is None:  # not enough punctuation: allow a cut between any two words
        cuts = _choose_cuts(words, image_count, total_seconds, punctuation_only=False)
    if cuts is None:
        return None
    edges = [0.0, *cuts, total_seconds]
    return [round(b - a, 3) for a, b in zip(edges, edges[1:])]
