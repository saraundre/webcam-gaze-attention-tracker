"""Looks at the test people made after the main results were known. Nothing here was planned as a test.

    python -m video_study.extra NPZ_FOLDER
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from gaze.calibration import DEFAULT_FEATURES, DEFAULT_RIDGE, fit

from . import analyse as A
from . import study as S


def repeatability(groups: list[np.ndarray]) -> float:
    """Share of the variance that lies between people (one-way intraclass correlation)."""
    groups = [g for g in groups if len(g) > 1]
    n, k = len(groups), np.array([len(g) for g in groups])
    grand = np.concatenate(groups).mean()
    between = sum(len(g) * (g.mean() - grand) ** 2 for g in groups) / (n - 1)
    within = sum(((g - g.mean()) ** 2).sum() for g in groups) / (k.sum() - n)
    size = (k.sum() - (k**2).sum() / k.sum()) / (n - 1)
    return float((between - within) / (between + (size - 1) * within))


def with_interval(values: list, statistic, seed: int = 0) -> dict:
    rng = np.random.default_rng(seed)
    draws = [statistic([values[i] for i in rng.integers(0, len(values), len(values))]) for _ in range(4000)]
    return dict(value=statistic(values), low=float(np.nanquantile(draws, 0.025)), high=float(np.nanquantile(draws, 0.975)), people=len(values))


def correlation(pairs: list) -> float:
    a = np.array(pairs)
    return float(np.corrcoef(a.T)[0, 1]) if np.ptp(a[:, 0]) and np.ptp(a[:, 1]) else np.nan


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    folder = parser.parse_args().folder
    people = json.loads((folder / "rows_test.json").read_text(encoding="utf-8"))
    result, ends, away, places = {}, [], {}, {"left": {}, "top": {}}
    for person in people:
        p = A.load(folder, person["name"])
        x, y = A.calibration_points(p)
        model = fit(x, y, DEFAULT_FEATURES, DEFAULT_RIDGE)
        end_x, end_y = A.end_points(p)
        shifts = np.array([q["shift_cm"] for q in person["pieces"]])
        if len(end_x) >= 7:
            minutes = (p.final[0, 0] - p.times[p.task == "dot_test"].max()) / 60
            ends.append((((model.predict(end_x) - end_y).mean(0) * p.screen_cm).tolist(), shifts.mean(0).tolist(), float(minutes)))
        seconds, tasks = A.durations(p.times, p.recording), ~np.isin(p.task, ("dot_test", "dot_test_final"))
        webcam = np.isfinite(p.features[:, 0])
        with np.errstate(invalid="ignore"):
            on = ((p.tobii >= 0) & (p.tobii < 1)).all(1)
        inside = np.isin(p.recording, np.unique(p.recording[on & tasks])) & tasks & webcam
        away[p.name] = [float(seconds[inside & ~on].sum() / seconds[inside].sum())]
        if (inside & ~on).any():
            guess, w = model.predict(p.features[inside & ~on]), seconds[inside & ~on]
            for axis, half in enumerate(S.HALVES):
                places[half][p.name] = [float(A.share(guess, w, axis))]
    for axis, name in enumerate(("across", "down")):
        groups = [np.array([q["shift_cm"][axis] for q in p["pieces"]]) for p in people]
        pairs = [(e[0][axis], e[1][axis]) for e in ends]
        result[name] = dict(
            repeatability_of_shift=with_interval(groups, repeatability),
            shift_sd_between_people_cm=float(np.std([g.mean() for g in groups], ddof=1)),
            end_dots_and_task_shift=with_interval(pairs, correlation),
            mean_size_end_dots_cm=float(np.mean([abs(a) for a, _ in pairs])), mean_size_tasks_cm=float(np.mean([abs(b) for _, b in pairs])),
        )
    minutes = [e[2] for e in ends]
    result["minutes_between_dot_tests"] = dict(median=float(np.median(minutes)), low=float(min(minutes)), high=float(max(minutes)))
    result["webcam_time_without_gaze_on_screen"] = S.over_people(away)
    result["webcam_share_in_that_time"] = {half: S.over_people(v) for half, v in places.items()}
    first, last = str(S.STRETCHES[0]), str(S.STRETCHES[-1])
    result["longest_minus_shortest_stretch"] = {
        k: S.over_people({p["name"]: [p["stretches"][last][i] - p["stretches"][first][i]] for p in people if last in p["stretches"]})
        for i, k in enumerate(("measured", "mixed"))
    }
    choices = json.loads(S.CHOICES.read_text(encoding="utf-8"))
    result["bars_that_miss"] = {
        h: {b: int(sum(1 - S.scores(S.bars_of(q[h], choices[h])[b], q[h]["truth"])[1] for p in people for q in p["pieces"])) for b in S.BARS}
        for h in S.HALVES
    }
    follow = {}
    for person in people:
        p = A.load(folder, person["name"])
        model = fit(*A.calibration_points(p), DEFAULT_FEATURES, DEFAULT_RIDGE)
        rows = np.concatenate([q["rows"] for q in A.pieces(p)])
        guess = model.predict(p.features[rows])
        follow[p.name] = [np.corrcoef(guess[:, a], p.tobii[rows, a])[0, 1] for a in (0, 1)]
    result["moment_to_moment_correlation"] = {n: S.over_people({k: [float(v[a])] for k, v in follow.items()}) for a, n in enumerate(("across", "down"))}
    pieces = [abs(q["left"]["webcam"] - q["left"]["truth"]) for p in people for q in p["pieces"]]
    result["left_error_of_pieces"] = {str(k): float(np.quantile(pieces, k)) for k in (0.5, 0.9, 0.95)}
    share = {h: [np.mean([q[h]["truth"] for q in p["pieces"]]) for p in people] for h in S.HALVES}
    result["true_share"] = {h: float(np.mean(v)) for h, v in share.items()}
    change = {h: sorted(100 * np.mean([abs(q["both"][h]["webcam"] - q["both"][h]["truth"]) - abs(q[h]["webcam"] - q[h]["truth"]) for q in p["pieces"]]) for p in people if "both" in p["pieces"][0]) for h in S.HALVES}
    result["change_with_end_dots_per_person"] = {h: np.round(v, 1).tolist() for h, v in change.items()}
    (S.RESULTS / "dwell_extra.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
