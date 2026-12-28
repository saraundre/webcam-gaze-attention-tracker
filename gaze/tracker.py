"""From pictures to a gaze record: one row per frame, then a summary."""

from __future__ import annotations

import csv
import json
import time
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

from .calibration import Calibration, fit
from .dwell import EYES_CLOSED, NO_FACE, Smoother, Zones, summarise
from .features import FaceFrame, describe, eyes_closed, vector

Frames = Iterable[tuple[float, np.ndarray]]  # seconds, picture
Reader = Callable[[np.ndarray], "FaceFrame | None"]


def camera_frames(source: int | str) -> Iterator[tuple[float, np.ndarray]]:
    """Frames from a camera number, or from a video file at its own speed."""
    capture = cv2.VideoCapture(source)
    if not capture.isOpened():
        raise RuntimeError(f"cannot open camera or video {source!r}")
    live = isinstance(source, int)
    rate = capture.get(cv2.CAP_PROP_FPS) or 30.0
    start, count = None, 0
    try:
        while True:
            ok, picture = capture.read()
            if not ok:
                return
            now = time.perf_counter()
            start = now if start is None else start  # cameras can take seconds to start
            yield (now - start if live else count / rate), picture
            count += 1
    finally:
        capture.release()


@dataclass
class Row:
    seconds: float
    state: str  # a zone such as r1c2, or off_screen, eyes_closed, no_face
    x: float | None = None  # fractions of the screen, after smoothing
    y: float | None = None


def track(
    frames: Frames, read: Reader, calibration: Calibration, zones: Zones, smooth_frames: int = 5
) -> Iterator[Row]:
    smoother = Smoother(smooth_frames)
    for seconds, picture in frames:
        face = read(picture)
        if face is None:
            smoother.reset()
            yield Row(seconds, NO_FACE)
            continue
        features = describe(face)
        if eyes_closed(features):
            smoother.reset()
            yield Row(seconds, EYES_CLOSED)
            continue
        point = calibration.predict(vector(features, calibration.feature_set))
        x, y = smoother.add(*point.tolist())
        yield Row(seconds, zones.of(x, y), x, y)


def calibrate(
    dots: list[tuple[float, float]],
    frames: Iterator[tuple[float, np.ndarray]],
    read: Reader,
    show_dot: Callable[[tuple[float, float], float], bool],
    settle: float = 0.8,
    collect: float = 1.0,
) -> tuple[Calibration, list[tuple[float, float]]]:
    """Show each dot, wait for the eyes to arrive, then take the median over the frames.

    Returns the calibration and the dots for which no open eyes were seen.
    """
    rows, targets, missed = [], [], []
    for dot in dots:
        start, seen, finished = None, [], False
        for seconds, picture in frames:
            start = seconds if start is None else start
            passed = seconds - start
            if not show_dot(dot, passed / (settle + collect)):
                raise KeyboardInterrupt("calibration stopped")
            if passed > settle + collect:
                finished = True
                break
            if passed < settle:
                continue
            face = read(picture)
            if face is not None:
                features = describe(face)
                if not eyes_closed(features):
                    seen.append(vector(features))
        if not finished:
            raise RuntimeError("the camera stopped during calibration; nothing was saved")
        if seen:
            rows.append(np.median(seen, axis=0))
            targets.append(dot)
        else:
            missed.append(dot)
    if len(rows) < max(3, len(dots) // 2):
        raise RuntimeError("too few dots with a visible face and open eyes; check the light and the camera")
    return fit(np.array(rows), np.array(targets)), missed


def save_session(rows: list[Row], zones: Zones, folder: Path) -> dict:
    """Write gaze.csv, summary.json and attention.png; return the summary."""
    from .picture import attention_map

    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "gaze.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["seconds", "state", "x", "y"])
        for r in rows:
            point = ["", ""] if r.x is None else [f"{r.x:.4f}", f"{r.y:.4f}"]
            writer.writerow([f"{r.seconds:.3f}", r.state, *point])
    summary = summarise([r.seconds for r in rows], [r.state for r in rows], zones)
    (folder / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    attention_map(rows, zones, summary, folder / "attention.png")
    return summary
