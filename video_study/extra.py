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
    draws = [statistic([values[i] for i in rng.integers(0, len(values), len(values))]) for _ in range(DRAWS)]
    return dict(value=statistic(values), low=float(np.nanquantile(draws, 0.025)), high=float(np.nanquantile(draws, 0.975)), people=len(values))


def line_at_the_middle(webcam: np.ndarray, truth: np.ndarray) -> tuple[float, float]:
    """Slope of webcam on eye tracker, and the webcam's offset where the eye tracker is at the middle of the screen.

    A calibration that pulls estimates towards the centre changes the slope. Only
    the offset at the middle moves gaze points across the border of the halves.
    """
    slope, start = np.polyfit(truth, webcam, 1)
    return float(slope), float(start + slope * 0.5 - 0.5)


def correlation(pairs: list) -> float:
    a = np.array(pairs)
    return float(np.corrcoef(a.T)[0, 1]) if np.ptp(a[:, 0]) and np.ptp(a[:, 1]) else np.nan


DRAWS = 4000  # new samples of people behind every interval
LARGE = 0.20  # an average left error above this counts as very large; the next person after the four is at 0.16
BLOCK = 320.0  # seconds


def largest_errors(folder: Path, people: list[dict], choices: dict) -> dict:
    """How much of the left-half results rests on the few people with very large errors.

    These people are picked by their result, so what remains is no estimate for
    a new group. It only shows what the averages rest on.
    """
    signed = {p["name"]: [q["left"]["webcam"] - q["left"]["truth"] for q in p["pieces"]] for p in people}
    error = {n: [abs(v) for v in values] for n, values in signed.items()}
    few = [n for n, v in error.items() if np.mean(v) > LARGE]
    by_task: dict[str, dict[str, float]] = {}
    for p in people:
        for q in p["pieces"]:
            by_task.setdefault(q["task"], {})[p["name"]] = q["left"]["truth"]
    guess = {p["name"]: [abs(np.mean([v for k, v in by_task[q["task"]].items() if k != p["name"]]) - q["left"]["truth"]) for q in p["pieces"]] for p in people}
    removed, middle = {}, {}
    for person in people:
        p = A.load(folder, person["name"])
        model = fit(*A.calibration_points(p), DEFAULT_FEATURES, DEFAULT_RIDGE)
        found = [(model.predict(p.features[q["rows"]])[:, 0], p.tobii[q["rows"], 0], q["seconds"]) for q in A.pieces(p)]
        shift = np.array([np.average(g - t, weights=w) for g, t, w in found])
        if len(found) > 1:
            others = (shift.sum() - shift) / (len(found) - 1)
            removed[p.name] = [abs(A.share(g - o, w, 0) - A.share(t, w, 0)) for (g, t, w), o in zip(found, others)]
        lines = [line_at_the_middle(g, t)[1] * p.screen_cm[0] for g, t, w in found if 0.05 <= A.share(t, w, 0) <= 0.95]
        if lines:
            middle[p.name] = [float(v) for v in lines]
    out = dict(
        people_with_very_large_errors=len(few), their_errors=sorted(round(float(np.mean(error[n])), 3) for n in few),
        next_largest=float(max(np.mean(v) for n, v in error.items() if n not in few)),
        people_with_a_smaller_error_than_the_guess=int(sum(np.mean(error[n]) < np.mean(guess[n]) for n in error)),
        median_person_guess=float(np.median([np.mean(v) for v in guess.values()])),
        median_person_signed=float(np.median([np.mean(v) for v in signed.values()])),
        people_with_a_negative_signed_error=int(sum(np.mean(v) < 0 for v in signed.values())),
        median_person_offset_at_the_middle_cm=float(np.median([np.mean(v) for v in middle.values()])),
    )
    for label, use in (("everyone", list(error)), ("without_them", [n for n in error if n not in few])):
        chosen = [p for p in people if p["name"] in use]

        def some(d):
            return S.over_people({k: v for k, v in d.items() if k in use})

        out[label] = dict(
            error=some(error), signed=some(signed), after_removing_the_shift_of_the_other_pieces=some(removed),
            offset_at_the_middle_cm=some(middle),
            repeatability_of_shift={n: with_interval([np.array([q["shift_cm"][a] for q in p["pieces"]]) for p in chosen], repeatability) for a, n in enumerate(("across", "down"))},
            pieces=sum(len(p["pieces"]) for p in chosen),
            bars_that_miss={b: int(sum(1 - S.scores(S.bars_of(q["left"], choices["left"])[b], q["left"]["truth"])[1] for p in chosen for q in p["pieces"])) for b in S.BARS},
        )
    return out


def reference_checks(folder: Path, people: list[dict]) -> dict:
    """Is the lasting shift a fault of the eye tracker? Its sideways offset at dots whose place is known, in cm."""
    offset, webcam_at_end, pairs = {}, {}, []
    for person in people:
        p = A.load(folder, person["name"])
        time, valid, found = p.raw_tobii[:, 0], np.isfinite(p.raw_tobii[:, 1]), []
        for t, dot in p.clicks:
            near = valid & (time >= t + A.CLICK_WINDOW[0]) & (time <= t + A.CLICK_WINDOW[1])
            if near.any():
                found.append((np.median(p.raw_tobii[near, 1]) - p.dots[int(dot), 0]) * p.screen_cm[0])
        offset[p.name] = [float(np.median(found))]
        pairs.append((offset[p.name][0], float(np.mean([q["shift_cm"][0] for q in person["pieces"]]))))
        end_x, end_y = A.end_points(p)
        if len(end_x) >= 7:
            miss = fit(*A.calibration_points(p), DEFAULT_FEATURES, DEFAULT_RIDGE).predict(end_x) - end_y
            webcam_at_end[p.name] = float(np.median(np.linalg.norm(miss * p.screen_cm, axis=1)))
    return dict(
        eye_tracker_sideways_offset_at_the_start_cm=S.over_people(offset),
        sd_between_people_cm=float(np.std([v[0] for v in offset.values()], ddof=1)),
        relation_to_the_webcam_shift_in_tasks=with_interval(pairs, correlation),
        webcam_distance_from_the_end_dots_cm_median=float(np.median(list(webcam_at_end.values()))),
        webcam_distance_in_tasks_cm_median=float(np.median([np.mean([q["error_cm"] for q in p["pieces"]]) for p in people])),
    )


def shift_from_other_time(folder: Path, people: list[dict]) -> dict:
    """Error by length when the shift of a person is taken only from time outside the 320-second block."""
    kept = {k: {str(n): {} for n in S.STRETCHES} for k in ("measured", "shift_from_other_time")}
    for person in people:
        p = A.load(folder, person["name"])
        model = fit(*A.calibration_points(p), DEFAULT_FEATURES, DEFAULT_RIDGE)
        found = A.pieces(p)
        rows, w = np.concatenate([q["rows"] for q in found]), np.concatenate([q["seconds"] for q in found])
        order = np.argsort(p.times[rows], kind="stable")
        rows, w = rows[order], w[order]
        g, t, clock = model.predict(p.features[rows])[:, 0], p.tobii[rows, 0], np.cumsum(w)
        blocks = int(clock[-1] // BLOCK)
        if blocks < 2:
            continue
        block, moved = (clock // BLOCK).astype(int), g.copy()
        for b in range(block.max() + 1):
            moved[block == b] -= np.average((g - t)[block != b], weights=w[block != b])
        for length in S.STRETCHES:
            number = (clock // length).astype(int)
            for key, guess in (("measured", g), ("shift_from_other_time", moved)):
                kept[key][str(length)][p.name] = [
                    abs(A.share(guess[number == k], w[number == k], 0) - A.share(t[number == k], w[number == k], 0)) for k in range(int(blocks * BLOCK // length))
                ]
    return {k: {n: S.over_people(v) for n, v in d.items()} for k, d in kept.items()}


def shift_checks(folder: Path, people: list[dict]) -> dict:
    """What is left of the error once a person's lasting shift is taken away, and whether people share a shift."""
    kept = {h: {} for h in S.HALVES}
    ranges, mean_shift, by_length, pull = {0: [], 1: []}, {0: {}, 1: {}}, {str(k): {} for k in S.STRETCHES}, {h: {"low": {}, "high": {}} for h in S.HALVES}
    left_out, at_end, common, loaded = {}, {}, {}, []
    for person in people:
        p = A.load(folder, person["name"])
        x, y = A.calibration_points(p)
        model = fit(x, y, DEFAULT_FEATURES, DEFAULT_RIDGE)
        end_x, end_y = A.end_points(p)
        found = A.pieces(p)
        left_out[p.name] = [float(np.linalg.norm(A.left_out_errors(x, y, DEFAULT_RIDGE) * p.screen_cm, axis=1).mean())]
        if len(end_x) >= 7:
            at_end[p.name] = [float(np.linalg.norm((model.predict(end_x) - end_y) * p.screen_cm, axis=1).mean())]
        guess = [model.predict(p.features[q["rows"]]) for q in found]
        truth, seconds = [p.tobii[q["rows"]] for q in found], [q["seconds"] for q in found]
        shift = np.array([np.average(g - t, axis=0, weights=w) for g, t, w in zip(guess, truth, seconds)])
        loaded.append((p, guess, truth, seconds, shift))
        for a, h in enumerate(S.HALVES):
            ranges[a].append(float(np.ptp(shift[:, a]) * p.screen_cm[a]))
            mean_shift[a][p.name] = [float(shift[:, a].mean() * p.screen_cm[a])]
            if len(found) > 1:
                others = (shift[:, a].sum() - shift[:, a]) / (len(found) - 1)
                kept[h][p.name] = [abs(A.share(g[:, a] - o, w, a) - A.share(t, w, a)) for g, t, w, o in zip(guess, truth, seconds, others)]
            for g, t, w in zip(guess, truth, seconds):
                true, miss = A.share(t, w, a), A.share(g, w, a) - A.share(t, w, a)
                if true < 0.5:
                    pull[h]["low"].setdefault(p.name, []).append(miss)
                elif true > 0.8:
                    pull[h]["high"].setdefault(p.name, []).append(miss)
        rows, w = np.concatenate([q["rows"] for q in found]), np.concatenate(seconds)
        order = np.argsort(p.times[rows], kind="stable")
        g, t, w = np.concatenate(guess)[order, 0], np.concatenate(truth)[order, 0], w[order]
        clock = np.cumsum(w)
        if clock[-1] >= S.STRETCHES[-1]:
            g = g - np.average(g - t, weights=w)
            for length in S.STRETCHES:
                number = (clock // length).astype(int)
                by_length[str(length)][p.name] = [abs(np.average(g[number == k] < 0.5, weights=w[number == k]) - np.average(t[number == k] < 0.5, weights=w[number == k])) for k in range(int(clock[-1] // length))]
    for a, h in enumerate(S.HALVES):
        shared = np.mean([v[0] for v in mean_shift[a].values()])
        common[h] = S.over_people({p.name: [A.share(g[:, a] - shared / p.screen_cm[a], w, a) - A.share(t, w, a) for g, t, w in zip(guess, truth, seconds)] for p, guess, truth, seconds, _ in loaded})
    return dict(
        error_after_removing_the_shift_of_the_other_pieces={h: S.over_people(v) for h, v in kept.items()},
        range_within_a_person_cm={n: float(np.median(ranges[a])) for a, n in enumerate(("across", "down"))},
        shift_common_to_all_people_cm={n: S.over_people(mean_shift[a]) for a, n in enumerate(("across", "down"))},
        signed_error_without_the_common_shift=common,
        signed_error_by_true_share={h: {k: S.over_people(v) for k, v in d.items() if len(v) > 4} for h, d in pull.items()},
        error_by_length_without_the_shift={k: S.over_people(v) for k, v in by_length.items()},
        distance_from_known_dots_cm=dict(left_out_dots_at_the_start=S.over_people(left_out), dots_at_the_end=S.over_people(at_end)),
    )


AREAS = {"two halves": (2, 1), "three columns": (3, 1), "four quarters": (2, 2), "nine fields": (3, 3)}  # columns, rows


def shares_of_areas(points: np.ndarray, seconds: np.ndarray, columns: int, rows: int) -> np.ndarray:
    """Share of time in every field of a grid. Points beside the screen count for the nearest field."""
    x, y = ((points[:, a] * n).astype(int).clip(0, n - 1) for a, n in ((0, columns), (1, rows)))
    return np.bincount(y * columns + x, weights=seconds, minlength=columns * rows) / seconds.sum()


def smaller_areas(folder: Path, people: list[dict]) -> dict:
    """The error when the screen is cut into more than two parts, and whether the shift of other people would do instead of one's own."""
    most, wrong = ({name: {} for name in AREAS} for _ in range(2))
    kept, sideways = {}, {}
    for person in people:
        p = A.load(folder, person["name"])
        model = fit(*A.calibration_points(p), DEFAULT_FEATURES, DEFAULT_RIDGE)
        found = [(model.predict(p.features[q["rows"]]), p.tobii[q["rows"]], q["seconds"]) for q in A.pieces(p)]
        for name, grid in AREAS.items():
            pairs = [(shares_of_areas(g, w, *grid), shares_of_areas(t, w, *grid)) for g, t, w in found]
            most[name][p.name] = [float(abs(a - b)[b.argmax()]) for a, b in pairs]
            wrong[name][p.name] = [float(abs(a - b).sum() / 2) for a, b in pairs]
        kept[p.name] = (found, p.screen_cm[0])
        sideways[p.name] = float(np.mean([np.average(g[:, 0] - t[:, 0], weights=w) for g, t, w in found]) * p.screen_cm[0])
    left = {}
    for name, (found, width) in kept.items():
        others = np.mean([v for n, v in sideways.items() if n != name]) / width
        left[name] = [abs(A.share(g[:, 0] - others, w, 0) - A.share(t, w, 0)) for g, t, w in found]
    return dict(
        error_of_the_area_looked_at_most={n: S.over_people(v) for n, v in most.items()},
        time_put_into_a_wrong_area={n: S.over_people(v) for n, v in wrong.items()},
        left_error_after_removing_the_average_shift_of_the_other_people=S.over_people(left),
    )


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
    result["shift"] = shift_checks(folder, people)
    first, last = str(S.STRETCHES[0]), str(S.STRETCHES[-1])
    result["longest_minus_shortest_stretch"] = {
        k: S.over_people({p["name"]: [p["stretches"][last][i] - p["stretches"][first][i]] for p in people if last in p["stretches"]})
        for i, k in enumerate(("measured", "mixed"))
    }
    choices = json.loads(S.CHOICES.read_text(encoding="utf-8"))
    result["largest_left_errors"] = largest_errors(folder, people, choices)
    result["reference"] = reference_checks(folder, people)
    result["smaller_areas"] = smaller_areas(folder, people)
    result["shift"]["error_by_length_with_the_shift_from_other_time"] = shift_from_other_time(folder, people)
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
    lines, errors, end_middle, screens = {0: {}, 1: {}}, [], {0: {}, 1: {}}, {}
    for person in people:
        p = A.load(folder, person["name"])
        model = fit(*A.calibration_points(p), DEFAULT_FEATURES, DEFAULT_RIDGE)
        end_x, end_y = A.end_points(p)
        screens[p.name] = p.screen_cm
        for q in A.pieces(p):
            guess, truth = model.predict(p.features[q["rows"]]), p.tobii[q["rows"]]
            for a in (0, 1):
                if 0.05 <= A.share(truth, q["seconds"], a) <= 0.95:
                    lines[a].setdefault(p.name, []).append(line_at_the_middle(guess[:, a], truth[:, a]))
                    if a == 0:
                        errors.append((lines[a][p.name][-1][1], A.share(guess, q["seconds"], 0) - A.share(truth, q["seconds"], 0)))
        if len(end_x) >= 7:
            for a in (0, 1):
                end_middle[a][p.name] = line_at_the_middle(model.predict(end_x)[:, a], end_y[:, a])[1]
    for a, name in enumerate(("across", "down")):
        offsets = [np.array(v)[:, 1] for v in lines[a].values()]
        result[name]["offset_at_the_middle"] = dict(
            pieces=int(sum(len(v) for v in offsets)), slope=S.over_people({k: [t[0] for t in v] for k, v in lines[a].items()}),
            size=S.over_people({k: [abs(t[1]) for t in v] for k, v in lines[a].items()}),
            repeatability=with_interval([v for v in offsets if len(v) > 1], repeatability),
            repeatability_in_cm=with_interval([np.array(v)[:, 1] * screens[k][a] for k, v in lines[a].items() if len(v) > 1], repeatability),
            end_dots_and_tasks=with_interval([(end_middle[a][k], float(np.mean([t[1] for t in v]))) for k, v in lines[a].items() if k in end_middle[a]], correlation),
        )
    result["across"]["offset_at_the_middle"]["correlation_with_error_of_left_share"] = correlation(errors)
    centred = {}
    for h in S.HALVES:
        rows = [(p["name"], q[h]) for p in people for q in p["pieces"]]
        made = [(n, e["truth"], S.scores([e["webcam"] - (e["points"][1] - e["points"][0]) / 2, e["webcam"] + (e["points"][1] - e["points"][0]) / 2], e["truth"])) for n, e in rows]
        per = {n: [m[2][1] for m in made if m[0] == n] for n, *_ in made}
        centred[h] = dict(miss=int(sum(1 - m[2][1] for m in made)), of=len(made), covered=S.over_people(per),
                          score=float(np.mean([np.mean([m[2][0] for m in made if m[0] == n]) for n in per])),
                          own_estimate_outside=int(sum(not (e["points"][0] - S.TOLERANCE <= e["webcam"] <= e["points"][1] + S.TOLERANCE) for _, e in rows)))
    result["points_bar_centred_on_the_webcam"] = centred
    from scipy.stats import spearmanr
    result["rank_correlation_by_task"] = {
        h: {t: round(float(spearmanr(*np.array([(q[h]["webcam"], q[h]["truth"]) for p in people for q in p["pieces"] if q["task"] == t]).T)[0]), 2) for t in sorted({q["task"] for p in people for q in p["pieces"]})}
        for h in S.HALVES
    }
    with_both = [p for p in people if "both" in p["pieces"][0]]
    chosen = choices["both"]["left"]["personal"]
    result["both_sets_predicted_and_actual_error"] = with_interval(
        [(float(np.mean([q["both"]["left"]["factors"][chosen][2] for q in p["pieces"]])),
          float(np.mean([abs(q["both"]["left"]["webcam"] - q["both"]["left"]["truth"]) for q in p["pieces"]]))) for p in with_both],
        lambda pairs: float(spearmanr(*np.array(pairs).T)[0]),
    )
    signs = {"left-out dots, start only": [], "left-out dots, both sets": [], "average shift at the end": [], "distance at the end": []}
    for person in with_both:
        p = A.load(folder, person["name"])
        x, y = A.calibration_points(p)
        end_x, end_y = A.end_points(p)
        actual = float(np.mean([abs(q["both"]["left"]["webcam"] - q["both"]["left"]["truth"]) for q in person["pieces"]]))
        miss = fit(x, y, DEFAULT_FEATURES, DEFAULT_RIDGE).predict(end_x)[:, 0] - end_y[:, 0]
        both_sets = A.left_out_errors(np.r_[x, end_x], np.r_[y, end_y], DEFAULT_RIDGE)[:, 0]
        for key, value in zip(signs, (np.sqrt((A.left_out_errors(x, y, DEFAULT_RIDGE)[:, 0] ** 2).mean()), np.sqrt((both_sets**2).mean()), abs(miss.mean()), np.sqrt((miss**2).mean()))):
            signs[key].append((float(value * p.screen_cm[0]), actual))
    result["signs_of_a_large_left_error_with_both_sets"] = {k: with_interval(v, lambda pairs: float(spearmanr(*np.array(pairs).T)[0])) for k, v in signs.items()}
    share = {h: [np.mean([q[h]["truth"] for q in p["pieces"]]) for p in people] for h in S.HALVES}
    result["true_share"] = {h: float(np.mean(v)) for h, v in share.items()}
    change = {h: sorted(100 * np.mean([abs(q["both"][h]["webcam"] - q["both"][h]["truth"]) - abs(q[h]["webcam"] - q[h]["truth"]) for q in p["pieces"]]) for p in people if "both" in p["pieces"][0]) for h in S.HALVES}
    result["change_with_end_dots_per_person"] = {h: np.round(v, 1).tolist() for h, v in change.items()}
    (S.RESULTS / "dwell_extra.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
