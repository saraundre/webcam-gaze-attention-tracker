"""Webcam dwell time against an infrared eye tracker, following paper/STUDY_PLAN.md."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from gaze.calibration import DEFAULT_FEATURES, DEFAULT_RIDGE, TYPICAL_SPREAD, fit
from gaze.features import CLOSED_EYE, FEATURE_SETS

from .dataset import FEATURES, QUERIES

TUNING = ("P_01", "P_02", "P_13", "P_19", "P_23", "P_27", "P_31", "P_38", "P_40", "P_45", "P_50", "P_54", "P_57", "P_58", "P_62")
NAMES = FEATURE_SETS[DEFAULT_FEATURES]
COLUMNS = [FEATURES.index(n) for n in NAMES]
SPREAD = np.array([TYPICAL_SPREAD[n] for n in NAMES])
LID = FEATURES.index("lid_opening")

# Seconds the webcam's time stamps run behind the eye tracker's (negative: ahead), measured on the tuning people.
LAG = {"Laptop": -0.43, "PC": -0.08}
CLICK_WINDOW = (-0.8, -0.2)  # frames around a click that serve as calibration
CLICK_RADIUS = 0.05  # a click belongs to a dot when it is this close, as a share of the screen width
TOBII_HALF_WINDOW = 0.017  # eye-tracker samples within this many seconds of a frame are averaged
SMALLEST_PIECE = 20.0  # seconds
LONGEST_FRAME = 0.25
DOT_SECONDS = 3.0  # how long each dot of the final test was shown


@dataclass
class Person:
    name: str
    setting: str
    screen_cm: np.ndarray
    distance_cm: float
    times: np.ndarray
    features: np.ndarray  # the five numbers; missing where no face or closed eyes
    task: np.ndarray
    recording: np.ndarray
    tobii: np.ndarray  # eye tracker's gaze at each frame, fractions of the screen
    dots: np.ndarray  # the nine positions, fractions of the screen
    clicks: np.ndarray  # seconds, number of the dot
    final: np.ndarray  # seconds, x, y of the dot in the final test
    raw_tobii: np.ndarray = field(repr=False)


def at_frames(times: np.ndarray, tobii: np.ndarray, half: float = TOBII_HALF_WINDOW) -> np.ndarray:
    """Mean eye-tracker gaze around each frame; missing when no sample is valid."""
    good = tobii[np.isfinite(tobii[:, 1])]
    low, high = np.searchsorted(good[:, 0], times - half), np.searchsorted(good[:, 0], times + half)
    total = np.vstack([np.zeros(2), np.cumsum(good[:, 1:], axis=0)])
    count = high - low
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(count[:, None] > 0, (total[high] - total[low]) / count[:, None], np.nan)


def load(folder: Path, name: str, lag: float | None = None) -> Person:
    d = np.load(Path(folder) / f"{name}.npz", allow_pickle=False)
    order = np.argsort(d["times"], kind="stable")
    times = d["times"][order] - (LAG[str(d["setting"])] if lag is None else lag)
    features = d["features"][order].astype(float)
    features[~(features[:, LID] >= CLOSED_EYE)] = np.nan
    tasks = {int(a): b for a, b, _ in d["recordings"]}
    recording = d["recording"][order]
    px, offset = d["screen_px"], d["page_offset"]
    inner = np.median(d["clicks"][:, 5:7], axis=0)
    xs, ys = (40, inner[0] / 2, inner[0] - 40), (40, inner[1] / 2, inner[1] - 40)
    dots = (np.array([(x, y) for y in ys for x in xs]) + offset) / px
    clicked = d["clicks"][:, 3:5] / px
    aspect = np.array([1, px[1] / px[0]])
    distance = np.linalg.norm((clicked[:, None] - dots[None]) * aspect, axis=2)
    near = distance.min(1) <= CLICK_RADIUS
    clicks = np.c_[d["clicks"][near, 0], distance[near].argmin(1)]
    final = d["final_dots"].copy()
    final[:, 1:] = (final[:, 1:] + offset) / px
    return Person(
        name, str(d["setting"]), d["screen_cm"], float(d["distance_cm"]), times, features[:, COLUMNS],
        np.array([tasks[r] for r in recording]), recording, at_frames(times, d["tobii"]), dots, clicks, final, d["tobii"],
    )


def calibration_points(p: Person, window: tuple[float, float] = CLICK_WINDOW) -> tuple[np.ndarray, np.ndarray]:
    """One row per dot: the median features over the frames before the clicks on it."""
    rows, targets = [], []
    use = (p.task == "dot_test") & np.isfinite(p.features[:, 0])
    for dot in range(9):
        near = np.zeros(len(p.times), bool)
        for t in p.clicks[p.clicks[:, 1] == dot, 0]:
            near |= (p.times >= t + window[0]) & (p.times <= t + window[1])
        if (near & use).any():
            rows.append(np.median(p.features[near & use], axis=0))
            targets.append(p.dots[dot])
    return np.array(rows), np.array(targets)


def end_points(p: Person) -> tuple[np.ndarray, np.ndarray]:
    """One row per dot of the final test: the median features from one to three seconds after it appeared.

    The log of the dots has gaps in a few recordings, so a dot can seem to stay
    longer than it did. Frames after three seconds belong to the next dot.
    """
    if not len(p.final):
        return np.empty((0, p.features.shape[1])), np.empty((0, 2))
    changed = np.any(np.diff(p.final[:, 1:], axis=0) != 0, axis=1)
    first = np.r_[0, np.flatnonzero(changed) + 1]
    stop = np.minimum(np.r_[p.final[first[1:], 0], p.final[-1, 0]], p.final[first, 0] + DOT_SECONDS)
    rows, targets = [], []
    for k, until in zip(first, stop):
        use = (p.task == "dot_test_final") & (p.times >= p.final[k, 0] + 1) & (p.times <= until) & np.isfinite(p.features[:, 0])
        if use.sum() >= 5:
            rows.append(np.median(p.features[use], axis=0))
            targets.append(p.final[k, 1:])
    return np.array(rows).reshape(-1, p.features.shape[1]), np.array(targets).reshape(-1, 2)


def left_out_errors(x: np.ndarray, y: np.ndarray, ridge: float) -> np.ndarray:
    """Error at each dot when the calibration is made from the other dots."""
    keep = ~np.eye(len(x), dtype=bool)
    return np.array([fit(x[k], y[k], DEFAULT_FEATURES, ridge).predict(x[i]) - y[i] for i, k in enumerate(keep)])


def drawn_calibrations(x: np.ndarray, y: np.ndarray, ridge: float, draws: int, rng) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Plausible calibrations: centre, weights (draws, k, 2) and level (draws, 2).

    The left-out errors give the size of what the calibration gets wrong. The
    weights and the level are drawn from the ridge regression's own spread for
    errors of that size, so gain errors and shifts are both included.
    """
    model = fit(x, y, DEFAULT_FEATURES, ridge)
    variance = (left_out_errors(x, y, ridge) ** 2).mean(0)
    z = (x - x.mean(0)) / SPREAD
    root = np.linalg.cholesky(np.linalg.inv(z.T @ z + ridge * np.eye(z.shape[1])))
    noise = rng.standard_normal((draws, z.shape[1], 2))
    weights = np.array(model.weights) + np.einsum("ij,djk->dik", root, noise) * np.sqrt(variance)
    level = np.array(model.screen_mean) + rng.standard_normal((draws, 2)) * np.sqrt(variance / len(x))
    return x.mean(0), weights, level


def durations(times: np.ndarray, recording: np.ndarray) -> np.ndarray:
    """Seconds each frame stands for, within its own recording."""
    gaps = np.diff(times, append=times[-1:])
    last = np.append(recording[1:] != recording[:-1], True)
    usual = np.median(gaps[~last]) if (~last).any() else 0.0
    return np.minimum(np.where(last, usual, gaps), LONGEST_FRAME)


def pieces(p: Person) -> list[dict]:
    """Rows of each question and phase in which both trackers have a point, the eye tracker's on the screen."""
    seconds = durations(p.times, p.recording)
    webcam = np.isfinite(p.features[:, 0])
    with np.errstate(invalid="ignore"):
        on_screen = ((p.tobii >= 0) & (p.tobii < 1)).all(1)
    result = []
    for query in QUERIES:
        for phase, task in (("reading", query), ("writing", f"{query}_writing")):
            mine = p.task == task
            both = mine & webcam & on_screen
            if seconds[both].sum() >= SMALLEST_PIECE:
                result.append(
                    dict(
                        query=query, phase=phase, rows=np.flatnonzero(both), seconds=seconds[both],
                        webcam_only=np.flatnonzero(mine & webcam & ~on_screen), all_seconds=seconds[mine].sum(),
                    )
                )
    return result


def share(points: np.ndarray, seconds: np.ndarray, axis: int) -> np.ndarray:
    """Share of time in the first half (left for axis 0, top for axis 1). Points may be (..., n)."""
    values = points[..., axis] if points.shape[-1] == 2 else points
    return ((values < 0.5) * seconds).sum(-1) / seconds.sum()


def shares_of(p: Person, draws: int = 1000, seed: int = 1, ridge: float = DEFAULT_RIDGE) -> list[dict]:
    """For every piece: the eye tracker's share, the webcam's, and the spread over plausible calibrations.

    Axis 0 is the left half, axis 1 the top half.
    """
    x, y = calibration_points(p)
    if len(x) < 7:
        return []
    model = fit(x, y, DEFAULT_FEATURES, ridge)
    centre, weights, level = drawn_calibrations(x, y, ridge, draws, np.random.default_rng(seed))
    start = p.times[p.task == "dot_test"].max()
    result = []
    for piece in pieces(p):
        rows, seconds = piece["rows"], piece["seconds"]
        estimate, truth = model.predict(p.features[rows]), p.tobii[rows]
        z = (p.features[rows] - centre) / SPREAD
        row = dict(
            person=p.name, setting=p.setting, query=piece["query"], phase=piece["phase"],
            seconds=float(seconds.sum()), all_seconds=float(piece["all_seconds"]),
            minutes_since_calibration=float((p.times[rows].mean() - start) / 60),
            error_cm=float((np.linalg.norm((estimate - truth) * p.screen_cm, axis=1) * seconds).sum() / seconds.sum()),
            shift_cm=((((estimate - truth) * p.screen_cm) * seconds[:, None]).sum(0) / seconds.sum()).tolist(),
        )
        for axis, half in ((0, "left"), (1, "top")):
            drawn = np.array([share(z @ weights[d, :, axis] + level[d, axis], seconds, axis) for d in range(draws)])
            row[half] = dict(
                truth=float(share(truth, seconds, axis)), webcam=float(share(estimate, seconds, axis)),
                low=float(np.quantile(drawn, 0.025)), high=float(np.quantile(drawn, 0.975)), spread=float(drawn.std()),
            )
        result.append(row)
    return result


def interval_score(low, high, truth, alpha: float = 0.05):
    """Width of the interval plus a fine for every miss, 2 / alpha times the distance missed by. Lower is better."""
    return (high - low) + 2 / alpha * (np.maximum(low - truth, 0) + np.maximum(truth - high, 0))
