"""Measure how far off the gaze estimate is, following docs/EVALUATION_PLAN.md.

    python -m evaluation.evaluate landmarks/ results/results.json

Nothing is fitted across people. Every calibration comes from the same person,
from pictures taken before the ones it is tested on. The one exception is the
"shuffled" comparison, which shows what happens without that rule.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import stats

from gaze.calibration import DEFAULT_FEATURES, DEFAULT_RIDGE, fit
from gaze.dwell import OFF_SCREEN, Zones
from gaze.features import FaceFrame, describe, eyes_closed, vector

TUNING = tuple(f"p{i:02d}" for i in range(5))
TEST = tuple(f"p{i:02d}" for i in range(5, 15))
POINTS = (9, 16, 25)
MAIN_POINTS = 16  # the program's default, a 4 by 4 grid of dots
WARM_UP = 25  # usable pictures of a day that may serve as calibration
SMALLEST_DAY = 50


@dataclass
class Person:
    name: str
    days: np.ndarray
    features: list[dict | None]  # None where no face was found
    target: np.ndarray  # fractions of the screen
    target_mm: np.ndarray
    face_mm: np.ndarray
    screen_mm: np.ndarray
    counts: dict

    def usable(self, day: str) -> np.ndarray:
        return np.array(
            [i for i in np.flatnonzero(self.days == day) if self.features[i] and not eyes_closed(self.features[i])],
            dtype=int,
        )

    def matrix(self, rows: np.ndarray, feature_set: str) -> np.ndarray:
        return np.array([vector(self.features[i], feature_set) for i in rows])


def load(folder: Path, name: str) -> Person:
    d = np.load(Path(folder) / f"{name}.npz")
    days = np.array([p.split("/")[0] for p in d["paths"]])
    target = d["target_px"] / d["screen_px"]
    outside = (target < 0).any(1) | (target >= 1).any(1)
    bad_days = sorted(set(days[outside]))
    keep = ~np.isin(days, bad_days)
    features = [
        describe(FaceFrame(points.astype(float), head.astype(float))) if np.isfinite(head[0, 0]) else None
        for points, head in zip(d["landmarks"][keep], d["heads"][keep])
    ]
    counts = {
        "pictures": len(days),
        "days_left_out": len(bad_days),
        "pictures_left_out": int((~keep).sum()),
        "no_face": sum(f is None for f in features),
        "eyes_closed": sum(f is not None and eyes_closed(f) for f in features),
    }
    return Person(name, days[keep], features, target[keep], d["target_mm"][keep], d["face_mm"][keep], d["screen_mm"], counts)


def errors(person: Person, rows: np.ndarray, estimate: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Distance on the screen in cm, and angle between the gaze directions in degrees."""
    difference_mm = (estimate - person.target[rows]) * person.screen_mm
    distance = np.linalg.norm(difference_mm, axis=1)
    # The screen axes in camera space, found from the person's own targets.
    flat = np.c_[person.target * person.screen_mm, np.ones(len(person.target))]
    axes = np.linalg.lstsq(flat, person.target_mm, rcond=None)[0][:2]
    true = person.target_mm[rows] - person.face_mm[rows]
    guess = true + difference_mm @ axes
    cosine = (true * guess).sum(1) / np.linalg.norm(true, axis=1) / np.linalg.norm(guess, axis=1)
    return distance / 10, np.degrees(np.arccos(np.clip(cosine, -1, 1)))


def right_zone(target: np.ndarray, estimate: np.ndarray, zones: Zones) -> tuple[float, float]:
    """Share of pictures put in the right zone, and share wrongly called off screen."""
    true = [zones.of(*t) for t in target]
    said = [zones.of(*e) for e in estimate]
    return float(np.mean([a == b for a, b in zip(true, said)])), float(np.mean([s == OFF_SCREEN for s in said]))


def share_off(target: np.ndarray, estimate: np.ndarray, zones: Zones) -> float:
    """How far the reported share of a zone is from the truth, on average over the zones.

    Every picture counts as the same length of time. As in the program, shares
    are taken over the time on screen. Opposite mistakes cancel out.
    """
    true = np.array([zones.of(*t) for t in target])
    said = np.array([zones.of(*e) for e in estimate])
    said = said[said != OFF_SCREEN]
    return float(np.mean([abs((true == n).mean() - (said == n).mean()) for n in zones.names()]))


def blocks(person: Person) -> list[tuple[str, np.ndarray, np.ndarray]]:
    """Days with enough pictures: (day, first 25 usable, all later usable)."""
    result = []
    for day in sorted(set(person.days)):
        rows = person.usable(day)
        if len(rows) >= SMALLEST_DAY:
            result.append((day, rows[:WARM_UP], rows[WARM_UP:]))
    return result


def run_person(person: Person, method: str, points: int = MAIN_POINTS, ridge: float = DEFAULT_RIDGE, split: str = "later", seed: int = 0) -> dict:
    """One person's result, over all their test pictures.

    split: "later" calibrates earlier the same day, "previous_day" on the last
    day before, "shuffled" on random pictures of the same day. "later_not_first"
    is "later" without the first day, which has no day before it.
    """
    rng = np.random.default_rng(seed)
    all_rows, estimates = [], []
    previous, skipped = None, False
    for _, warm_up, later in blocks(person):
        calibration, test = warm_up[-points:], later
        if split == "previous_day":
            calibration, previous = previous, calibration
            if calibration is None:
                continue
        elif split == "later_not_first" and not all_rows and not skipped:
            skipped = True
            continue
        elif split == "shuffled":
            order = rng.permutation(np.r_[warm_up, later])
            calibration, test = order[:points], order[WARM_UP:]
        if method == "floor":
            estimate = np.repeat(person.target[calibration].mean(0)[None], len(test), axis=0)
        else:
            model = fit(person.matrix(calibration, method), person.target[calibration], method, ridge)
            estimate = model.predict(person.matrix(test, method))
        all_rows.append(test)
        estimates.append(estimate)
    rows, estimate = np.concatenate(all_rows), np.concatenate(estimates)
    distance, angle = errors(person, rows, estimate)
    result = {"days": len(all_rows), "pictures": len(rows), "cm": distance.mean(), "cm_median": float(np.median(distance)), "degrees": angle.mean()}
    result["cm_across"], result["cm_down"] = (np.abs(estimate - person.target[rows]) * person.screen_mm / 10).mean(0)
    for label, zones in (("left_right", Zones(1, 2)), ("2x2", Zones(2, 2)), ("3x3", Zones(3, 3))):
        result[f"right_{label}"], result["called_off_screen"] = right_zone(person.target[rows], estimate, zones)
    for label, zones in (("left_right", Zones(1, 2)), ("top_bottom", Zones(2, 1)), ("2x2", Zones(2, 2))):
        by_day = [share_off(person.target[r], e, zones) for r, e in zip(all_rows, estimates)]
        result[f"share_off_{label}"] = np.mean(by_day)
    result["right_top_bottom"] = right_zone(person.target[rows], estimate, Zones(2, 1))[0]
    return {k: float(v) if isinstance(v, (float, np.floating)) else v for k, v in result.items()}


def over_people(values: list[float]) -> dict:
    """Mean over people with a 95% interval (t distribution)."""
    v = np.array(values, dtype=float)
    half = stats.t.ppf(0.975, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v))
    return {"mean": round(v.mean(), 4), "low": round(v.mean() - half, 4), "high": round(v.mean() + half, 4)}


MEASURES = ("cm", "cm_median", "degrees", "cm_across", "cm_down", "right_left_right", "right_2x2", "right_3x3", "called_off_screen")
# Added after the first run on the test people; not in the plan.
ADDED = ("right_top_bottom", "share_off_left_right", "share_off_top_bottom", "share_off_2x2")


def condition(people: list[Person], **settings) -> dict:
    each = {p.name: run_person(p, **settings) for p in people}
    return {
        **{m: over_people([r[m] for r in each.values()]) for m in MEASURES + ADDED},
        "people": {n: {k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()} for n, r in each.items()},
    }


def evaluate(people: list[Person]) -> dict:
    main = dict(method=DEFAULT_FEATURES)
    result = {
        "counts": {p.name: p.counts for p in people},
        "settings": {"features": DEFAULT_FEATURES, "ridge": DEFAULT_RIDGE, "calibration_points": MAIN_POINTS},
        "main": {m: condition(people, method=m) for m in ("floor", "head", "head+place", "iris", DEFAULT_FEATURES)},
        "points": {str(n): condition(people, points=n, **main) for n in POINTS},
        "previous_day": condition(people, split="previous_day", **main),
        "shuffled": condition(people, split="shuffled", **main),
    }
    ours = result["main"][DEFAULT_FEATURES]
    pairs = {
        "floor minus iris+head": (result["main"]["floor"], ours),
        "iris minus iris+head": (result["main"]["iris"], ours),
        "9 points minus 16": (result["points"]["9"], ours),
        "16 points minus 25": (ours, result["points"]["25"]),
        "same day minus shuffled": (ours, result["shuffled"]),
        "day before minus same day": (result["previous_day"], condition(people, split="later_not_first", **main)),
    }
    result["cm_differences"] = {
        name: over_people([a["people"][p.name]["cm"] - b["people"][p.name]["cm"] for p in people])
        for name, (a, b) in pairs.items()
    }
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("landmarks", type=Path)
    parser.add_argument("out", type=Path)
    options = parser.parse_args()
    result = evaluate([load(options.landmarks, name) for name in TEST])
    options.out.parent.mkdir(parents=True, exist_ok=True)
    options.out.write_text(json.dumps(result, indent=1), encoding="utf-8")
    for name, r in result["main"].items():
        print(f"{name:<10} {r['cm']['mean']:.2f} cm  {r['degrees']['mean']:.2f} deg  2x2 {r['right_2x2']['mean']:.0%}")


if __name__ == "__main__":
    main()
