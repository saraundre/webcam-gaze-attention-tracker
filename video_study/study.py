"""The whole comparison: choices on fifteen people, then one run on the other thirty-six.

    python -m video_study.study tune NPZ_FOLDER
    python -m video_study.study test NPZ_FOLDER
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from gaze.calibration import DEFAULT_FEATURES, DEFAULT_RIDGE, fit

from . import analyse as A

RESULTS = Path(__file__).parents[1] / "results"
CHOICES = RESULTS / "dwell_choices.json"
EYE_TRACKER_LIMIT_CM = 3.0
DRAWS = 1000
FACTORS = np.round(np.arange(0.5, 6.01, 0.25), 2)
STRETCHES = (10, 20, 40, 80, 160, 320)
HALVES = ("left", "top")
BARS = ("new error at every point", "one size", "same calibration error", "personal", "personal, scaled")


def eye_tracker_error(p: A.Person) -> dict[str, float | None]:
    """Median distance in cm between the eye tracker's gaze and dots whose place is known."""
    start = []
    for t, dot in p.clicks:
        near = (p.raw_tobii[:, 0] >= t + A.CLICK_WINDOW[0]) & (p.raw_tobii[:, 0] <= t + A.CLICK_WINDOW[1])
        gaze = p.raw_tobii[near & np.isfinite(p.raw_tobii[:, 1]), 1:]
        if len(gaze):
            start.append(np.linalg.norm((np.median(gaze, axis=0) - p.dots[int(dot)]) * p.screen_cm))
    end = None
    if len(p.final):
        t = p.raw_tobii[:, 0]
        use = (t >= p.final[0, 0]) & (t <= p.final[-1, 0]) & np.isfinite(p.raw_tobii[:, 1])
        index = np.searchsorted(p.final[:, 0], t[use]).clip(0, len(p.final) - 1)
        moved = np.r_[0, np.flatnonzero(np.any(np.diff(p.final[:, 1:], axis=0) != 0, axis=1)) + 1]
        since = t[use] - p.final[moved[np.searchsorted(moved, index, side="right") - 1], 0]
        off = np.linalg.norm((p.raw_tobii[use, 1:] - p.final[index, 1:]) * p.screen_cm, axis=1)
        if (since > 1).any():
            end = float(np.median(off[since > 1]))
    return dict(start=float(np.median(start)) if start else None, end=end)


def person_rows(p: A.Person, typical_variance: np.ndarray | None, seed: int = 1) -> dict | None:
    """Everything needed about one person: shares, drawn shares per factor, errors per stretch."""
    x, y = A.calibration_points(p)
    if len(x) < 7:
        return None
    model = fit(x, y, DEFAULT_FEATURES, DEFAULT_RIDGE)
    misses = A.left_out_errors(x, y, DEFAULT_RIDGE)
    own_variance = (misses**2).mean(0)
    rng = np.random.default_rng(seed)
    centre, weights, level = A.drawn_calibrations(x, y, DEFAULT_RIDGE, DRAWS, rng)
    change, moved = weights - np.array(model.weights), level - np.array(model.screen_mean)
    start = p.times[p.task == "dot_test"].max()
    rows = []
    for piece in A.pieces(p):
        r, seconds = piece["rows"], piece["seconds"]
        z = (p.features[r] - centre) / A.SPREAD
        estimate, truth = model.predict(p.features[r]), p.tobii[r]
        row = dict(
            task=f"{piece['query']} {piece['phase']}", phase=piece["phase"], seconds=float(seconds.sum()),
            all_seconds=float(piece["all_seconds"]), minutes=float((p.times[r].mean() - start) / 60),
            error_cm=float(np.average(np.linalg.norm((estimate - truth) * p.screen_cm, axis=1), weights=seconds)),
            shift_cm=np.average((estimate - truth) * p.screen_cm, axis=0, weights=seconds).tolist(),
            quarters=[A.share(np.where(q[:, None], 0.0, 1.0).repeat(2, 1), seconds, 0) for q in _quarters(estimate)],
            quarters_truth=[A.share(np.where(q[:, None], 0.0, 1.0).repeat(2, 1), seconds, 0) for q in _quarters(truth)],
        )
        for axis, half in enumerate(HALVES):
            shared = z @ change[:, :, axis].T + moved[:, axis]  # (frames, draws)
            base = estimate[:, axis][:, None]
            w = seconds / seconds.sum()
            drawn = lambda k: ((base + k * shared) < 0.5).T @ w
            fresh = misses[rng.integers(0, len(misses), (len(r), 200)), axis]
            entry = dict(
                truth=float(A.share(truth, seconds, axis)), webcam=float(A.share(estimate, seconds, axis)),
                points=_bar(((base - fresh) < 0.5).T @ w),
                factors=[_bar(drawn(k)) for k in FACTORS],
            )
            if typical_variance is not None:
                ratio = np.sqrt(typical_variance[axis] / p.screen_cm[axis] ** 2 / own_variance[axis])
                entry["same"] = [_bar(drawn(k * ratio)) for k in FACTORS]
            row[half] = entry
        rows.append(row)
    return dict(
        name=p.name, setting=p.setting, distance_cm=p.distance_cm, dots=len(x), eye_tracker=eye_tracker_error(p),
        variance_cm=(own_variance * p.screen_cm**2).tolist(), pieces=rows, stretches=stretch_errors(p, model, rng),
        dot_tests={t: _dot_error(p, model, t) for t in ("dot_test", "dot_test_final")},
    )


def _bar(shares: np.ndarray) -> list[float]:
    return [float(np.quantile(shares, 0.025)), float(np.quantile(shares, 0.975)), float(shares.std())]


def _quarters(points: np.ndarray) -> list[np.ndarray]:
    left, top = points[:, 0] < 0.5, points[:, 1] < 0.5
    return [left & top, ~left & top, left & ~top, ~left & ~top]


def _dot_error(p: A.Person, model, task: str) -> list[float] | None:
    """Mean distance to the eye tracker's gaze in cm and in degrees."""
    use = (p.task == task) & np.isfinite(p.features[:, 0]) & np.isfinite(p.tobii[:, 0])
    if use.sum() < 30:
        return None
    cm = float(np.linalg.norm((model.predict(p.features[use]) - p.tobii[use]) * p.screen_cm, axis=1).mean())
    return [cm, float(np.degrees(np.arctan(cm / p.distance_cm)))]


def stretch_errors(p: A.Person, model, rng) -> dict[str, list]:
    """Error of the left share by length of the stretch: measured, and with a new error at every point."""
    found = A.pieces(p)
    if not found:
        return {}
    rows = np.concatenate([q["rows"] for q in found])
    seconds = np.concatenate([q["seconds"] for q in found])
    order = np.argsort(p.times[rows], kind="stable")
    rows, seconds = rows[order], seconds[order]
    truth, estimate = p.tobii[rows, 0], model.predict(p.features[rows])[:, 0]
    # the same scatter without the session's shift, handed out again to random moments: no error is shared
    miss = estimate - truth
    mixed = truth + rng.permutation(miss - np.average(miss, weights=seconds))
    clock = np.cumsum(seconds)
    result = {}
    for length in STRETCHES:
        number = (clock // length).astype(int)
        errors = []
        for k in range(int(clock[-1] // length)):
            mine = number == k
            w = seconds[mine] / seconds[mine].sum()
            errors.append([abs(((e[mine] < 0.5) * 1.0 - (truth[mine] < 0.5)) @ w) for e in (estimate, mixed)])
        if errors:
            result[str(length)] = np.mean(errors, axis=0).tolist()
    return result


def usable(person: dict) -> bool:
    e = person["eye_tracker"]
    return bool(person["pieces"]) and all(v is None or v <= EYE_TRACKER_LIMIT_CM for v in e.values())


def over_people(values: dict[str, list[float]], seed: int = 0) -> dict:
    """Mean of the people's means with a 95% interval from resampling people."""
    means = np.array([np.mean(v) for v in values.values() if len(v)])
    drawn = means[np.random.default_rng(seed).integers(0, len(means), (10000, len(means)))].mean(1)
    return dict(mean=float(means.mean()), low=float(np.quantile(drawn, 0.025)), high=float(np.quantile(drawn, 0.975)), people=len(means))


def scores(bar, truth) -> tuple[float, float, float]:
    low, high = max(bar[0], 0.0), min(bar[1], 1.0)
    return float(A.interval_score(low, high, truth)), float(low <= truth <= high), high - low


def choose(people: list[dict]) -> dict:
    """The one-size bar and the two factors, from the tuning people only."""
    choices = {}
    for half in HALVES:
        entries = [q[half] for p in people for q in p["pieces"]]
        miss = [abs(e["webcam"] - e["truth"]) for e in entries]
        pick = {}
        for key in ("factors", "same"):
            covered = [np.mean([scores(e[key][i], e["truth"])[1] for e in entries]) for i in range(len(FACTORS))]
            reached = np.flatnonzero(np.array(covered) >= 0.95)
            pick[key] = int(reached[0]) if len(reached) else len(FACTORS) - 1
        choices[half] = dict(one_size=float(np.quantile(miss, 0.95)), personal=pick["factors"], same=pick["same"])
    return choices


def bars_of(entry: dict, choice: dict) -> dict[str, list[float]]:
    w, unit = entry["webcam"], int(np.flatnonzero(FACTORS == 1)[0])
    return {
        "new error at every point": entry["points"],
        "one size": [w - choice["one_size"], w + choice["one_size"], choice["one_size"] / 1.96],
        "same calibration error": entry["same"][choice["same"]],
        "personal": entry["factors"][unit],
        "personal, scaled": entry["factors"][choice["personal"]],
    }


def summary(people: list[dict], choices: dict) -> dict:
    out = dict(people=len(people), pieces=sum(len(p["pieces"]) for p in people))
    out["minutes"] = float(sum(q["seconds"] for p in people for q in p["pieces"]) / 60)
    for half in HALVES:
        by_task: dict[str, dict[str, float]] = {}
        for p in people:
            for q in p["pieces"]:
                by_task.setdefault(q["task"], {})[p["name"]] = q[half]["truth"]
        webcam, equal, others, signed, against_equal, against_others = ({} for _ in range(6))
        bars = {b: dict(score={}, covered={}, width={}) for b in BARS}
        for p in people:
            n = p["name"]
            for store in (webcam, equal, others, signed, against_equal, against_others):
                store[n] = []
            for b in BARS:
                for store in bars[b].values():
                    store[n] = []
            for q in p["pieces"]:
                e = q[half]
                rest = [v for k, v in by_task[q["task"]].items() if k != n]
                miss = abs(e["webcam"] - e["truth"])
                webcam[n].append(miss)
                signed[n].append(e["webcam"] - e["truth"])
                equal[n].append(abs(0.5 - e["truth"]))
                against_equal[n].append(miss - equal[n][-1])
                if len(rest) >= 3:
                    others[n].append(abs(np.mean(rest) - e["truth"]))
                    against_others[n].append(miss - others[n][-1])
                for b, bar in bars_of(e, choices[half]).items():
                    for store, value in zip(bars[b].values(), scores(bar, e["truth"])):
                        store[n].append(value)
        block = dict(
            webcam=over_people(webcam), equal_split=over_people(equal), other_people=over_people(others),
            webcam_minus_equal=over_people(against_equal), webcam_minus_others=over_people(against_others),
            signed=over_people(signed), median_person=float(np.median([np.mean(v) for v in webcam.values()])),
            worst_person=float(max(np.mean(v) for v in webcam.values())),
        )
        block["bars"] = {b: {k: over_people(v) for k, v in s.items()} for b, s in bars.items()}
        for b in BARS:
            if b != "one size":
                block["bars"][b]["score_minus_one_size"] = over_people(
                    {n: np.subtract(bars[b]["score"][n], bars["one size"]["score"][n]).tolist() for n in webcam}
                )
        block["bars"]["personal, scaled"]["score_minus_same"] = over_people(
            {n: np.subtract(bars["personal, scaled"]["score"][n], bars["same calibration error"]["score"][n]).tolist() for n in webcam}
        )
        block["relation"] = relation(people, half, choices[half])
        tasks = {}
        for task in by_task:
            pairs = np.array([(q[half]["webcam"], q[half]["truth"]) for p in people for q in p["pieces"] if q["task"] == task])
            if len(pairs) >= 8:
                tasks[task] = dict(people=len(pairs), r=float(np.corrcoef(pairs.T)[0, 1]), webcam=float(pairs[:, 0].mean()), eye_tracker=float(pairs[:, 1].mean()))
        block["tasks"] = tasks
        out[half] = block
    out["quarters"] = over_people({p["name"]: [np.abs(np.subtract(q["quarters"], q["quarters_truth"])).mean() for q in p["pieces"]] for p in people})
    out["error_cm"] = over_people({p["name"]: [q["error_cm"] for q in p["pieces"]] for p in people})
    out["dots"] = {
        t: {u: over_people({p["name"]: [p["dot_tests"][t][i]] for p in people if p["dot_tests"][t]}) for i, u in enumerate(("cm", "degrees"))}
        for t in ("dot_test", "dot_test_final")
    }
    out["stretches"] = {
        str(s): {k: over_people({p["name"]: [p["stretches"][str(s)][i]] for p in people if str(s) in p["stretches"]}) for i, k in enumerate(("measured", "mixed"))}
        for s in STRETCHES if sum(str(s) in p["stretches"] for p in people) >= 5
    }
    long_enough = [p for p in people if all(str(s) in p["stretches"] for s in STRETCHES)]
    out["stretches_same_people"] = {
        str(s): {k: over_people({p["name"]: [p["stretches"][str(s)][i]] for p in long_enough}) for i, k in enumerate(("measured", "mixed"))}
        for s in STRETCHES
    } if len(long_enough) >= 5 else {}
    return out


def relation(people: list[dict], half: str, choice: dict, seed: int = 0) -> dict:
    """Rank correlation over people between the bar's half width and the actual error."""
    from scipy.stats import rankdata

    def ranks(a, b):
        return float(np.corrcoef(rankdata(a), rankdata(b))[0, 1])

    actual = np.array([np.mean([abs(q[half]["webcam"] - q[half]["truth"]) for q in p["pieces"]]) for p in people])
    axis = HALVES.index(half)
    predicted = {
        "personal, scaled": np.array([np.mean([q[half]["factors"][choice["personal"]][2] for q in p["pieces"]]) for p in people]),
        "same calibration error": np.array([np.mean([q[half]["same"][choice["same"]][2] for q in p["pieces"]]) for p in people]),
        "miss at the left-out dots": np.array([np.sqrt(p["variance_cm"][axis]) for p in people]),
    }
    rng, out = np.random.default_rng(seed), {}
    draws = rng.integers(0, len(people), (4000, len(people)))
    for name, value in predicted.items():
        some = [ranks(value[d], actual[d]) for d in draws if len(set(d)) > 3]
        out[name] = dict(r=ranks(value, actual), low=float(np.nanquantile(some, 0.025)), high=float(np.nanquantile(some, 0.975)))
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("tune", "test"))
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    names = sorted(f.stem for f in args.folder.glob("P_*.npz"))
    if args.step == "tune":
        names = [n for n in names if n in A.TUNING]
        loaded = [A.load(args.folder, n) for n in names]
        first = [person_rows(p, None) for p in loaded]
        kept = [p for p, r in zip(loaded, first) if r and usable(r)]
        typical = np.mean([r["variance_cm"] for r in first if r and usable(r)], axis=0)
        rows = [person_rows(p, typical) for p in kept]
        choices = choose(rows)
        CHOICES.write_text(json.dumps(dict(typical_variance_cm=typical.tolist(), **choices), indent=2) + "\n", encoding="utf-8")
        left_out = {p.name: r["eye_tracker"] if r else "too few dots" for p, r in zip(loaded, first) if not (r and usable(r))}
    else:
        if set(names) & set(A.TUNING):
            raise SystemExit("the test folder holds tuning people")
        choices = json.loads(CHOICES.read_text(encoding="utf-8"))
        loaded = [A.load(args.folder, n) for n in names]
        every = [(p.name, person_rows(p, np.array(choices["typical_variance_cm"]))) for p in loaded]
        rows = [r for _, r in every if r and usable(r)]
        left_out = {n: r["eye_tracker"] if r else "too few dots" for n, r in every if not (r and usable(r))}
    result = dict(step=args.step, left_out=left_out, choices=choices, **summary(rows, choices))
    (RESULTS / f"dwell_{args.step}.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    (args.folder / f"rows_{args.step}.json").write_text(json.dumps(rows), encoding="utf-8")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
