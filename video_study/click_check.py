"""Entry check of question 7 in paper/STUDY_PLAN.md: where is the gaze just before a click?

    python -m video_study.click_check EOTT_FOLDER NPZ_FOLDER

It uses the eye tracker and the first group only, and calculates no webcam estimate.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from . import analyse as A
from .dataset import QUERIES, read_log

TASKS = (*QUERIES, *(f"{q}_writing" for q in QUERIES))
LEFT_OUT = ("P_27", "P_54")
WINDOWS = ((-0.8, -0.2), (-0.6, 0.0), (-0.4, 0.0), (-0.2, 0.0))
FEWEST_FRAMES = 3


def task_clicks(log: list[dict], screen_px: np.ndarray, screen_cm: np.ndarray) -> np.ndarray:
    """Rows of seconds, x, y (fractions of the screen). Clicks within 1 s and 1 cm of the last one are dropped."""
    kept: list[tuple[float, float, float]] = []
    for e in log:
        if e.get("type") != "mouseclick" or e["webpage"].split("/")[-1].removesuffix(".htm") not in TASKS:
            continue
        click = (e["epoch"] / 1000, e["screenX"] / screen_px[0], e["screenY"] / screen_px[1])
        if kept and click[0] - kept[-1][0] < 1:
            if np.hypot((click[1] - kept[-1][1]) * screen_cm[0], (click[2] - kept[-1][2]) * screen_cm[1]) < 1:
                continue
        kept.append(click)
    return np.array(kept, dtype=float).reshape(-1, 3)


def gaze_minus_click(p: A.Person, clicks: np.ndarray, window: tuple[float, float]) -> np.ndarray:
    """One row in cm per click that counts; missing where the eye tracker has no gaze."""
    rows = []
    for t, x, y in clicks:
        frames = (p.times >= t + window[0]) & (p.times <= t + window[1]) & np.isfinite(p.features[:, 0])
        if frames.sum() < FEWEST_FRAMES:
            continue
        near = (p.raw_tobii[:, 0] >= t + window[0]) & (p.raw_tobii[:, 0] <= t + window[1]) & np.isfinite(p.raw_tobii[:, 1])
        gaze = np.median(p.raw_tobii[near, 1:], axis=0) if near.any() else np.full(2, np.nan)
        rows.append((gaze - (x, y)) * p.screen_cm)
    return np.array(rows).reshape(-1, 2)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("npz", type=Path)
    options = parser.parse_args()
    found: dict[tuple, list] = {w: [] for w in WINDOWS}
    for name in A.TUNING:
        if name in LEFT_OUT:
            continue
        p = A.load(options.npz, name)
        screen_px = np.load(options.npz / f"{name}.npz")["screen_px"]
        clicks = task_clicks(read_log(options.folder / name), screen_px, p.screen_cm)
        for window in WINDOWS:
            offsets = gaze_minus_click(p, clicks, window)
            seen = offsets[np.isfinite(offsets[:, 0])]
            found[window].append((len(offsets), np.median(np.hypot(*seen.T)), *np.median(seen, axis=0)))
    result = []
    for window, rows in found.items():
        table = np.array(rows)
        result.append(
            dict(
                window_s=window, people=len(table), people_with_5_clicks=int((table[:, 0] >= 5).sum()),
                fewest_clicks=int(table[:, 0].min()), most_clicks=int(table[:, 0].max()),
                distance_cm_average=round(float(table[:, 1].mean()), 2),
                distance_cm_median=round(float(np.median(table[:, 1])), 2),
                sideways_cm_average=round(float(table[:, 2].mean()), 2),
                up_down_cm_average=round(float(table[:, 3].mean()), 2),
            )
        )
    chosen = min(result, key=lambda r: r["distance_cm_average"])
    passed = dict(
        clicks=chosen["people_with_5_clicks"] >= 10,
        distance=chosen["distance_cm_median"] <= 3,
        sideways=abs(chosen["sideways_cm_average"]) <= 1,
    )
    out = Path(__file__).parents[1] / "results" / "click_check.json"
    out.write_text(json.dumps(dict(chosen=chosen["window_s"], passed=passed, windows=result), indent=2) + "\n", encoding="utf-8")
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
