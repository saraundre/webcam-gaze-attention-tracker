"""Turn a row of gaze points in time into dwell time per part of the screen."""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass

import numpy as np

OFF_SCREEN, EYES_CLOSED, NO_FACE = "off_screen", "eyes_closed", "no_face"

# A frame stands for the time until the next one, but never for longer than
# this, so a stalled camera does not turn into attention.
LONGEST_FRAME = 0.25


@dataclass(frozen=True)
class Zones:
    """The screen cut into equal rows and columns.

    Gaze from a webcam is off by a few centimetres. A point that lands a little
    outside the screen (up to `margin`, as a fraction of the screen) counts for
    the nearest zone; only points further out count as off screen.
    """

    rows: int = 2
    columns: int = 2
    margin: float = 0.15

    def names(self) -> list[str]:
        return [f"r{r + 1}c{c + 1}" for r in range(self.rows) for c in range(self.columns)]

    def of(self, x: float, y: float) -> str:
        low, high = -self.margin, 1 + self.margin
        if not (low <= x <= high and low <= y <= high):
            return OFF_SCREEN
        column = min(self.columns - 1, max(0, int(x * self.columns)))
        row = min(self.rows - 1, max(0, int(y * self.rows)))
        return f"r{row + 1}c{column + 1}"


class Smoother:
    """Running median over the last few gaze points, to damp single-frame jumps."""

    def __init__(self, frames: int = 5):
        self.frames = frames
        self._points: list[tuple[float, float]] = []

    def add(self, x: float, y: float) -> tuple[float, float]:
        self._points = (self._points + [(x, y)])[-self.frames :]
        mx, my = np.median(self._points, axis=0)
        return float(mx), float(my)

    def reset(self) -> None:
        self._points = []


def frame_durations(times: list[float], longest: float = LONGEST_FRAME) -> list[float]:
    """Seconds each frame stands for. The last one gets the usual spacing."""
    if not times:
        return []
    gaps = np.diff(times)
    if (gaps < 0).any():
        raise ValueError("times must not go backwards")
    last = float(np.median(gaps)) if len(gaps) else 0.0
    return [min(float(g), longest) for g in [*gaps, last]]


def summarise(times: list[float], states: list[str], zones: Zones) -> dict:
    """Dwell time, share of on-screen time, visits and longest visit per zone."""
    if len(times) != len(states):
        raise ValueError("times and states differ in number")
    keys = [*zones.names(), OFF_SCREEN, EYES_CLOSED, NO_FACE]
    seconds: dict[str, float] = OrderedDict((k, 0.0) for k in keys)
    visits, longest = dict.fromkeys(keys, 0), dict.fromkeys(keys, 0.0)
    current, run = None, 0.0
    for state, duration in zip(states, frame_durations(times)):
        seconds[state] += duration
        if state != current:
            visits[state] += 1
            current, run = state, 0.0
        run += duration
        longest[state] = max(longest[state], run)
    on_screen = sum(seconds[k] for k in zones.names())
    return {
        "seconds_total": round(sum(seconds.values()), 3),
        "seconds_on_screen": round(on_screen, 3),
        "zones": {
            k: {
                "seconds": round(seconds[k], 3),
                "share_of_on_screen": round(seconds[k] / on_screen, 4) if on_screen else None,
                "visits": visits[k],
                "longest_visit": round(longest[k], 3),
            }
            for k in zones.names()
        },
        **{f"seconds_{k}": round(seconds[k], 3) for k in (OFF_SCREEN, EYES_CLOSED, NO_FACE)},
    }
