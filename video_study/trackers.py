"""Is the lasting error a fault of one program? Other kinds of tracker on the same recordings (question 8 of the plan).

    python -m video_study.trackers tune NPZ_FOLDER EYES_FOLDER [--network FOLDER]
    python -m video_study.trackers test NPZ_FOLDER EYES_FOLDER [--network FOLDER]

NPZ_FOLDER holds the files of video_study.dataset, EYES_FOLDER those of
video_study.eye_pixels. Every tracker sees the same frames, learns from the
same nine clicked dots and is scored by the same code.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

from gaze.calibration import DEFAULT_RIDGE

from . import analyse as A
from . import extra as X
from . import study as S
from .eye_pixels import eye_features

CHOICES = S.RESULTS / "tracker_choices.json"
LANDMARKS, PIXELS, PLAIN, NETWORK, AVERAGE = "landmarks", "eye pixels", "eye pixels, WebGazer's own setting", "network", "average of the trackers"
RIDGES = (0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0)
ONE_CM = 1.0  # question 8b: a lasting shift of the border counts when it is larger than this; 1 cm moves a left share by about 3 points
SEES_HALF = 0.5  # question 8b: an answer counts only for a tracker that shows at least this part of a sideways movement
SEES_ANYTHING = 0.25  # entry check
NONE = "no conclusion"
HALF = 0.5  # question 8c: below this the shifts are not mainly shared
LARGEST = 4  # the paper shows its results with and without the four people with very large errors


@dataclass(frozen=True)
class Setting:
    """A linear calibration. The features are divided by `spread` before the ridge is applied."""

    spread: float | tuple[float, ...]
    ridge: float
    level: bool = True  # False: no free level, as in WebGazer


class Line:
    """Ridge regression from features to the screen. Works for more features than dots."""

    def __init__(self, x: np.ndarray, y: np.ndarray, setting: Setting) -> None:
        self.spread = np.asarray(setting.spread, dtype=float)
        self.centre = x.mean(0) if setting.level else np.zeros(x.shape[1])
        self.start = y.mean(0) if setting.level else np.zeros(2)
        z = (x - self.centre) / self.spread
        self.weights = z.T @ np.linalg.solve(z @ z.T + setting.ridge * np.eye(len(z)), y - self.start)

    def predict(self, x: np.ndarray) -> np.ndarray:
        return (x - self.centre) / self.spread @ self.weights + self.start


@dataclass
class Session:
    """What one tracker says about one person: a screen point for every frame and for the dots."""

    points: np.ndarray  # (frames, 2), missing where there is no face or the eyes are closed
    left_out: np.ndarray  # miss at each dot of the start when the others make the calibration
    guess: np.ndarray  # the same for a guess that knows only the other dots
    end: np.ndarray  # estimates for the dots at the end
    end_dots: np.ndarray


def run(p: A.Person, features: np.ndarray, setting: Setting) -> Session:
    """Calibrate on the nine dots at the start and estimate everything else."""
    mine = replace(p, features=np.where(np.isfinite(p.features[:, :1]), features, np.nan))
    x, y = A.calibration_points(mine)
    line = Line(x, y, setting)
    end_x, end_y = A.end_points(mine)
    others = ~np.eye(len(x), dtype=bool)
    return Session(
        points=line.predict(mine.features),
        left_out=np.array([Line(x[k], y[k], setting).predict(x[i]) - y[i] for i, k in enumerate(others)]),
        guess=np.array([y[k].mean(0) - y[i] for i, k in enumerate(others)]),
        end=line.predict(end_x), end_dots=end_y,
    )


def average(sessions: list[Session]) -> Session:
    first = sessions[0]
    return Session(
        points=np.mean([s.points for s in sessions], axis=0), left_out=np.mean([s.left_out for s in sessions], axis=0),
        guess=first.guess, end=np.mean([s.end for s in sessions], axis=0), end_dots=first.end_dots,
    )


class Same:
    """For code that wants a model: the features are already screen points."""

    @staticmethod
    def predict(points: np.ndarray) -> np.ndarray:
        return points


def score(p: A.Person, s: Session) -> dict:
    """Everything reported about one tracker and one person."""

    def cm(miss):
        return float(np.linalg.norm(miss * p.screen_cm, axis=1).mean()) if len(miss) else None

    seen = replace(p, features=s.points)
    pieces = A.pieces(seen)
    guess, truth = [s.points[q["rows"]] for q in pieces], [p.tobii[q["rows"]] for q in pieces]
    seconds, every = [q["seconds"] for q in pieces], A.durations(p.times, p.recording)
    shift = np.array([np.average(g - t, axis=0, weights=w) for g, t, w in zip(guess, truth, seconds)])
    rows = []
    for k, (q, g, t, w) in enumerate(zip(pieces, guess, truth, seconds)):
        whole = np.sort(np.r_[q["rows"], q["webcam_only"]])
        row = dict(
            task=f"{q['query']} {q['phase']}", shift_cm=(shift[k] * p.screen_cm).tolist(), slope=[None, None], middle_cm=[None, None],
            error_cm=float(np.average(np.linalg.norm((g - t) * p.screen_cm, axis=1), weights=w)),
            left_all_webcam_time=float(A.share(s.points[whole], every[whole], 0)),
        )
        for a, half in enumerate(S.HALVES):
            true = float(A.share(t, w, a))
            row[half] = dict(truth=true, webcam=float(A.share(g, w, a)))
            if 0.05 <= true <= 0.95:  # as in the paper: otherwise the middle lies outside the gaze that was seen
                slope, middle = X.line_at_the_middle(g[:, a], t[:, a])
                row["slope"][a], row["middle_cm"][a] = slope, float(middle * p.screen_cm[a])
            if len(pieces) > 1:
                others = (shift[:, a].sum() - shift[k, a]) / (len(pieces) - 1)
                row[half]["without_shift"] = float(A.share(g[:, a] - others, w, a))
        rows.append(row)
    g, t = np.concatenate(guess), np.concatenate(truth)
    return dict(
        name=p.name, pieces=rows, left_out_cm=cm(s.left_out), constant_guess_cm=cm(s.guess),
        end_cm=cm(s.end - s.end_dots) if len(s.end) >= 7 else None,
        end_shift_cm=((s.end - s.end_dots).mean(0) * p.screen_cm).tolist() if len(s.end) >= 7 else None,
        follow=[float(np.corrcoef(g[:, a], t[:, a])[0, 1]) for a in (0, 1)],
        stretches=S.stretch_errors(seen, Same, np.random.default_rng(1)),
    )


def load_eyes(folder: Path, base: Path, p: A.Person) -> np.ndarray:
    """The 120 numbers for every frame, in the order of the person's frames."""
    d, old = np.load(Path(folder) / f"{p.name}.npz"), np.load(Path(base) / f"{p.name}.npz")
    if not (np.array_equal(d["times"], old["times"]) and np.array_equal(d["recording"], old["recording"])):
        raise ValueError(f"{p.name}: the two files do not hold the same frames")
    return eye_features(d["grey"][np.argsort(d["times"], kind="stable")])


def load_network(folder: Path, base: Path, p: A.Person) -> dict[str, np.ndarray]:
    """Direction of gaze in degrees, and the point in cm where that line meets the plane of the camera."""
    d, old = np.load(Path(folder) / f"{p.name}.npz"), np.load(Path(base) / f"{p.name}.npz")
    if not (np.array_equal(d["times"], old["times"]) and np.array_equal(d["recording"], old["recording"])):
        raise ValueError(f"{p.name}: the network's file does not hold the same frames")
    order = np.argsort(d["times"], kind="stable")
    g, eyes = d["direction"][order].astype(float), d["place_cm"][order].astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        return {
            "direction": np.degrees(np.c_[np.arctan2(g[:, 0], -g[:, 2]), np.arctan2(g[:, 1], -g[:, 2])]),
            "point": eyes[:, :2] + g[:, :2] * (eyes[:, 2] / -g[:, 2])[:, None],
        }


LAND = Setting(tuple(A.SPREAD), DEFAULT_RIDGE)
WEBGAZER = Setting(1.0, 1e-5, level=False)
NETWORK_SPREAD = {"direction": 5.0, "point": 5.0}


def choose(persons: list[A.Person], sets: list[dict], forms: dict[str, float | tuple]) -> dict:
    """The form of the features and the ridge with the smallest distance from the dots at the end.

    When the best ridge is the first or the last of the row, the row goes on until it is not.
    """
    tried: dict[tuple, dict] = {}

    def distance(name: str, ridge: float) -> float:
        if (name, ridge) not in tried:
            ends = [run(p, f[name], Setting(forms[name], ridge)) for p, f in zip(persons, sets)]
            far = [np.linalg.norm((s.end - s.end_dots) * p.screen_cm, axis=1).mean() for p, s in zip(persons, ends) if len(s.end) >= 7]
            if not np.isfinite(far).all():
                raise ValueError(f"{name}: a distance from the dots at the end is missing")
            tried[name, ridge] = dict(features=name, spread=forms[name], ridge=ridge, end_cm=float(np.mean(far)), people=len(far))
        return tried[name, ridge]["end_cm"]

    for name in forms:
        row = list(RIDGES)
        while True:
            best = min(row, key=lambda r: distance(name, r))
            if best == row[0] and best > 2e-6:
                row.insert(0, best / 10)
            elif best == row[-1] and best < 9e5:
                row.append(best * 10)
            else:
                break
    return dict(min(tried.values(), key=lambda t: t["end_cm"]), tried=list(tried.values()))


def mean_of(rows: list[dict], key: str) -> float:
    return float(np.mean([r[key] for r in rows if r[key] is not None]))


def slopes(rows: list[dict], axis: int) -> dict[str, list[float]]:
    return {r["name"]: v for r in rows if (v := [q["slope"][axis] for q in r["pieces"] if q["slope"][axis] is not None])}


def gate(rows: list[dict]) -> dict:
    """Does the tracker follow the gaze at all? The limits were written down before it was run."""
    follow = float(np.mean([r["follow"][0] for r in rows]))
    out = dict(left_out_cm=mean_of(rows, "left_out_cm"), constant_guess_cm=mean_of(rows, "constant_guess_cm"), follow_across=follow,
               slope_across=float(np.mean([np.mean(v) for v in slopes(rows, 0).values()])))
    return dict(out, passed=bool(out["left_out_cm"] < out["constant_guess_cm"] and follow >= 0.5 and out["slope_across"] >= SEES_ANYTHING))


def people_of(folder: Path, step: str) -> list[A.Person]:
    """The people the paper uses: a clean eye tracker, at least seven dots and one long enough piece."""
    names = json.loads((Path(folder) / f"rows_{step}.json").read_text(encoding="utf-8"))
    return [A.load(folder, r["name"]) for r in names]


def tune(folder: Path, eyes: Path, network: Path | None) -> dict:
    """Settings and entry check of every tracker, on the first group only."""
    persons = people_of(folder, "tune")
    grey = [{"grey values": load_eyes(eyes, folder, p)} for p in persons]
    sets = {LANDMARKS: ([{"five numbers": p.features} for p in persons], {"five numbers": LAND.spread}), PIXELS: (grey, {"grey values": 255.0})}
    if network:
        sets[NETWORK] = ([load_network(network, folder, p) for p in persons], NETWORK_SPREAD)
    out = {}
    for kind, (features, forms) in sets.items():
        for p, f in zip(persons, features):
            for name, values in f.items():
                if not np.isfinite(values[np.isfinite(p.features[:, 0])]).all():
                    raise ValueError(f"{p.name}: {kind}, {name}, is missing in frames that the first tracker has")
        best = choose(persons, features, forms)
        name, setting = best["features"], LAND if kind == LANDMARKS else Setting(best["spread"], best["ridge"])
        out[kind] = dict(best, gate=gate([score(p, run(p, f[name], setting)) for p, f in zip(persons, features)]))
    out[LANDMARKS]["used"] = "ridge 1, as before; what this rule would have chosen is only shown"
    out[PLAIN] = dict(gate=gate([score(p, run(p, f["grey values"], WEBGAZER)) for p, f in zip(persons, grey)]))
    return out


def lasting_size(groups: list[np.ndarray]) -> float:
    """Spread between people (standard deviation) once the scatter between a person's own pieces is taken out."""
    groups = [g for g in groups if len(g) > 1]
    n, k = len(groups), np.array([len(g) for g in groups])
    grand = np.concatenate(groups).mean()
    between = sum(len(g) * (g.mean() - grand) ** 2 for g in groups) / (n - 1)
    within = sum(((g - g.mean()) ** 2).sum() for g in groups) / (k.sum() - n)
    size = (k.sum() - (k**2).sum() / k.sum()) / (n - 1)
    return float(np.sqrt(max((between - within) / size, 0)))


def in_true_gaze(people: list[tuple]) -> float:
    """How far the lasting shift moves the border between the halves, in cm of true gaze.

    A tracker that shows only half of every movement shows only half of its
    shift, while its border is as far off as before. So the size is divided by
    the average slope. Each person is a pair: offsets and slopes of the pieces.
    """
    slope = np.mean([s.mean() for _, s in people])
    return float(lasting_size([m for m, _ in people]) / slope) if slope > 0 else np.nan


def common_to_all(people: list[tuple]) -> float:
    """How far the estimates lie to one side on average over all people, in cm of true gaze (the border lies as far to the other side)."""
    slope = np.mean([s.mean() for _, s in people])
    return float(np.mean([m.mean() for m, _ in people]) / slope) if slope > 0 else np.nan


def is_lasting(size: dict, common: dict, slope: float) -> str:
    """The answer to question 8b."""
    found = answer(size, ONE_CM, ONE_CM)
    if slope < SEES_HALF:
        return "unclear, sees too little of a movement"
    if found == "no" and (common["low"] > ONE_CM or common["high"] < -ONE_CM):
        return "a lasting shift that is common to all people"
    if found == "no" and not (common["low"] > -ONE_CM and common["high"] < ONE_CM):
        return "unclear, a shift common to all people is not ruled out"
    return found


def of_the_average(groups: list[np.ndarray]) -> float:
    """Repeatability of a person's average over all pieces, from that of a single piece (Spearman-Brown)."""
    r, k = max(X.repeatability(groups), 0.0), len(groups) / sum(1 / len(g) for g in groups)
    return k * r / (1 + (k - 1) * r)


def ranks(values) -> np.ndarray:
    from scipy.stats import rankdata

    return np.stack([rankdata(column) for column in np.array(values, dtype=float).T], axis=1)


def rank(pairs: list) -> float:
    """Rank correlation of two columns."""
    return X.correlation(ranks(pairs)) if len(pairs) else np.nan


def rank_held(rows: list) -> float:
    """Rank correlation of the first two columns with all others held constant."""
    a = ranks(rows)
    held = np.c_[np.ones(len(a)), a[:, 2:]]
    rest = a[:, :2] - held @ np.linalg.lstsq(held, a[:, :2], rcond=None)[0]
    return float(np.corrcoef(rest.T)[0, 1]) if min(rest.std(axis=0)) > 1e-6 else np.nan


def answer(found: dict, yes_above: float, no_below: float | None) -> str:
    if found["low"] > yes_above:
        return "yes"
    return "no" if no_below is not None and found["high"] < no_below else "unclear"


def middles(people: list[dict], axis: int) -> dict[str, dict[str, float]]:
    """Each person's offset at the middle of the screen in cm, by task."""
    found = {p["name"]: {q["task"]: q["middle_cm"][axis] for q in p["pieces"] if q["middle_cm"][axis] is not None} for p in people}
    return {n: v for n, v in found.items() if v}


def alone(people: list[dict], mean_truth: dict[tuple, float]) -> dict:
    """One tracker on its own: questions 8a, 8b and 8d."""
    out = dict(people=len(people), pieces=sum(len(p["pieces"]) for p in people))
    for a, (half, side) in enumerate(zip(S.HALVES, ("across", "down"))):
        miss = {p["name"]: [abs(q[half]["webcam"] - q[half]["truth"]) for q in p["pieces"]] for p in people}
        freed = {p["name"]: [abs(q[half]["without_shift"] - q[half]["truth"]) for q in p["pieces"] if "without_shift" in q[half]] for p in people}
        guess = {p["name"]: [abs(mean_truth[half, q["task"], p["name"]] - q[half]["truth"]) for q in p["pieces"]] for p in people}
        out[half] = dict(
            error=S.over_people(miss), median_person=float(np.median([np.mean(v) for v in miss.values()])),
            signed=S.over_people({p["name"]: [q[half]["webcam"] - q[half]["truth"] for q in p["pieces"]] for p in people}),
            error_minus_other_people=S.over_people({n: [np.mean(miss[n]) - np.mean(guess[n])] for n in miss}),
            without_shift=S.over_people(freed),
        )
        shift = [np.array([q["shift_cm"][a] for q in p["pieces"]]) for p in people]
        seen, offset = slopes(people, a), {n: np.array(list(v.values())) for n, v in middles(people, a).items()}
        several = [(v, np.array(seen[n])) for n, v in offset.items() if len(v) > 1]
        slope, size, common = S.over_people(seen), X.with_interval(several, in_true_gaze), X.with_interval(several, common_to_all)
        out[side] = dict(
            follow=S.over_people({p["name"]: [p["follow"][a]] for p in people}), slope=slope,
            lasting_shift_cm=size, shift_common_to_all_cm=common, lasting=is_lasting(size, common, slope["mean"]),
            lasting_shift_on_the_trackers_own_scale_cm=lasting_size([m for m, _ in several]),
            repeatability_at_the_middle=X.with_interval([m for m, _ in several], X.repeatability), repeatability_of_the_average=of_the_average(list(offset.values())),
            repeatability_of_the_average_shift=X.with_interval(shift, X.repeatability),
        )
    for key in ("left_out_cm", "constant_guess_cm", "end_cm"):
        out[key] = S.over_people({p["name"]: [p[key]] for p in people if p[key] is not None})
    out["error_cm"] = S.over_people({p["name"]: [q["error_cm"] for q in p["pieces"]] for p in people})
    first, last = str(S.STRETCHES[0]), str(S.STRETCHES[-1])
    long_enough = [p for p in people if last in p["stretches"]]
    if len(long_enough) >= 3:
        left = S.over_people({p["name"]: [p["stretches"][last][0] - p["stretches"][last][1]] for p in long_enough})
        out["length"] = dict(
            {f"error_at_{n}_seconds": S.over_people({p["name"]: [p["stretches"][n][0]] for p in long_enough}) for n in (first, last)},
            more_than_independent_misses_would_leave=left, more=answer(left, 0.0, 0.0),
        )
    return out


def left_errors(people: list[dict]) -> dict[str, float]:
    return {p["name"]: float(np.mean([abs(q["left"]["webcam"] - q["left"]["truth"]) for q in p["pieces"]])) for p in people}


def together(one: list[dict], two: list[dict], offset: dict[str, float], worst: list[str]) -> dict:
    """Do two trackers have the shift in the same people? Question 8c."""
    out = {}
    for a, side in enumerate(("across", "down")):
        m, o = middles(one, a), middles(two, a)
        mean_m, mean_o = ({n: float(np.mean(list(v.values()))) for n, v in d.items()} for d in (m, o))
        both = [n for n in mean_m if n in mean_o]
        e, f = ({p["name"]: p["end_shift_cm"][a] for p in t if p["end_shift_cm"]} for t in (one, two))
        found = X.with_interval([(mean_m[n], mean_o[n]) for n in both], rank)
        drift = []
        for n in both:
            tasks = [k for k in m[n] if k in o[n]]
            if len(tasks) > 1:
                pair = np.array([(m[n][k], o[n][k]) for k in tasks])
                drift.append(pair - pair.mean(0))
        entry = dict(
            everyone=found, shared=answer(found, 0.0, HALF),
            if_the_shift_were_the_same=float(np.sqrt(np.prod([of_the_average([np.array(list(v.values())) for v in d.values()]) for d in (m, o)]))),
            without_the_four=X.with_interval([(mean_m[n], mean_o[n]) for n in both if n not in worst], rank),
            at_the_dots_at_the_end=X.with_interval([(e[n], f[n]) for n in e if n in f], rank),
            from_piece_to_piece_within_a_person=X.with_interval(drift, lambda v: X.correlation(np.concatenate(v))),
        )
        if side == "across":
            s, t = (np.mean([np.mean(v) for v in slopes(d, 0).values()]) for d in (one, two))
            entry["with_the_eye_tracker_corrected"] = X.with_interval([(mean_m[n] + s * offset[n], mean_o[n] + t * offset[n]) for n in both], rank)
        out[side] = entry
    return out


def below_the_others(people: list[dict], without_sign: bool = False) -> dict[str, float]:
    """How far a person's left share by the webcam lies below (or away from) that of the others in the same tasks. Needs one tracker only."""
    by_task: dict[str, dict[str, float]] = {}
    for p in people:
        for q in p["pieces"]:
            by_task.setdefault(q["task"], {})[p["name"]] = q["left_all_webcam_time"]
    out = {}
    for p in people:
        gaps = [np.mean([v for n, v in by_task[q["task"]].items() if n != p["name"]]) - q["left_all_webcam_time"] for q in p["pieces"] if len(by_task[q["task"]]) > 1]
        out[p["name"]] = float(np.mean(np.abs(gaps) if without_sign else gaps))
    return out


def warning(one: list[dict], two: list[dict] | None) -> dict:
    """What a webcam user could see without an eye tracker, against the error of the first tracker's left share. Question 8e."""
    error, below, away = left_errors(one), below_the_others(one), below_the_others(one, without_sign=True)
    out = dict(one_tracker_alone=X.with_interval([(below[n], error[n]) for n in error], rank))
    if two:
        other = {p["name"]: {q["task"]: q["left_all_webcam_time"] for q in p["pieces"]} for p in two}
        apart = {p["name"]: float(np.mean([abs(q["left_all_webcam_time"] - other[p["name"]][q["task"]]) for q in p["pieces"]])) for p in one}
        added = X.with_interval([(apart[n], error[n], below[n], away[n]) for n in error], rank_held)
        out.update(
            difference_between_the_two=S.over_people({n: [v] for n, v in apart.items()}),
            difference_and_error=X.with_interval([(apart[n], error[n]) for n in error], rank),
            what_the_second_tracker_adds=added, adds="yes" if added["low"] > 0 else "not shown",
        )
    return out


def without_conclusions(block: dict, words: tuple = ("lasting", "more", "against_landmarks", "shared", "adds")) -> None:
    """Takes the words yes, no and so on out of a block. The numbers stay."""
    for key, value in block.items():
        if key in words and isinstance(value, str):
            block[key] = NONE
        elif isinstance(value, dict):
            without_conclusions(value, words)


def summary(rows: dict[str, list[dict]], offset: dict[str, float], passed: dict[str, bool] | None = None) -> dict:
    """All answers to question 8 from the rows of every tracker."""
    names = [p["name"] for p in rows[LANDMARKS]]
    if any([p["name"] for p in people] != names for people in rows.values()):
        raise ValueError("the trackers do not have the same people")
    truth: dict[tuple, dict[str, float]] = {}
    for p in rows[LANDMARKS]:
        for q in p["pieces"]:
            for half in S.HALVES:
                truth.setdefault((half, q["task"]), {})[p["name"]] = q[half]["truth"]
    mean_truth = {(h, t, n): float(np.mean([v for m, v in d.items() if m != n])) if len(d) > 1 else 0.5 for (h, t), d in truth.items() for n in d}
    out = {kind: alone(people, mean_truth) for kind, people in rows.items()}
    first = left_errors(rows[LANDMARKS])
    worst = sorted(first, key=lambda n: -first[n])[:LARGEST]
    for kind, people in rows.items():
        offsets, mine = middles(people, 0), left_errors(people)
        out[kind]["the_four_of_the_first_tracker"] = dict(
            left_error=sorted(mine[n] for n in worst), offset_at_the_middle_cm=sorted(float(np.mean(list(offsets[n].values()))) for n in worst if n in offsets))
        if kind != LANDMARKS:
            for half in S.HALVES:
                pairs = {p["name"]: [np.mean([abs(q[half]["webcam"] - q[half]["truth"]) for q in t["pieces"]]) for t in (p, f)] for p, f in zip(people, rows[LANDMARKS])}
                found = S.over_people({n: [a - b] for n, (a, b) in pairs.items()})
                out[kind][half]["error_minus_landmarks"] = found
                out[kind][half]["against_landmarks"] = {"yes": "clearly worse", "no": "clearly better"}.get(answer(found, 0.0, 0.0), "no clear difference")
    kinds = [k for k in rows if k not in (PLAIN, AVERAGE)]
    pairs = [(a, b) for i, a in enumerate(kinds) for b in kinds[i + 1 :]]
    out["same_people"] = {f"{a} and {b}": together(rows[a], rows[b], offset, worst) for a, b in pairs}
    out["warning"] = dict(alone=warning(rows[LANDMARKS], None), **{f"{a} and {b}": warning(rows[a], rows[b]) for a, b in pairs if a == LANDMARKS})
    failed = [k for k in kinds if passed and not passed.get(k, True)]
    for kind in (*failed, PLAIN, AVERAGE):
        if kind in out:
            without_conclusions(out[kind])
    for a, b in pairs:
        if a in failed or b in failed:
            without_conclusions(out["same_people"][f"{a} and {b}"])
            without_conclusions(out["warning"].get(f"{a} and {b}", {}))
    return out


def eye_tracker_offset(p: A.Person) -> float:
    """Sideways offset of the eye tracker at the clicked dots, in cm."""
    time, valid, found = p.raw_tobii[:, 0], np.isfinite(p.raw_tobii[:, 1]), []
    for t, dot in p.clicks:
        near = valid & (time >= t + A.CLICK_WINDOW[0]) & (time <= t + A.CLICK_WINDOW[1])
        if near.any():
            found.append((np.median(p.raw_tobii[near, 1]) - p.dots[int(dot), 0]) * p.screen_cm[0])
    return float(np.median(found))


def compare(folder: Path, eyes: Path, network: Path | None, step: str) -> dict:
    choices = json.loads(CHOICES.read_text(encoding="utf-8"))
    rows: dict[str, list[dict]] = {}
    offset, empty = {}, 0
    for p in people_of(folder, step):
        offset[p.name] = eye_tracker_offset(p)
        grey, c = load_eyes(eyes, folder, p), choices[PIXELS]
        seen = np.isfinite(p.features[:, 0])
        empty += int((seen & ((grey[:, :60] == 255).all(1) | (grey[:, 60:] == 255).all(1))).sum())
        sessions = {LANDMARKS: run(p, p.features, LAND), PIXELS: run(p, grey, Setting(c["spread"], c["ridge"])), PLAIN: run(p, grey, WEBGAZER)}
        if network:
            c = choices[NETWORK]
            sessions[NETWORK] = run(p, load_network(network, folder, p)[c["features"]], Setting(tuple(c["spread"]) if isinstance(c["spread"], list) else c["spread"], c["ridge"]))
        for kind, s in sessions.items():
            if not np.array_equal(np.isfinite(s.points[:, 0]), seen):
                raise ValueError(f"{p.name}: {kind} is missing in other frames than the first tracker")
        good = [k for k in (LANDMARKS, PIXELS, NETWORK) if k in sessions and choices[k]["gate"]["passed"]]
        if len(good) > 1:
            sessions[AVERAGE] = average([sessions[k] for k in good])
        for kind, s in sessions.items():
            rows.setdefault(kind, []).append(score(p, s))
    (Path(eyes) / f"rows_trackers_{step}.json").write_text(json.dumps(rows), encoding="utf-8")
    passed = {k: choices[k]["gate"]["passed"] for k in rows if k != AVERAGE}
    out = dict(entry_check_passed=passed, **summary(rows, offset, passed))
    out["frames_with_an_eye_that_has_no_size"] = empty
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=("tune", "test"))
    parser.add_argument("folder", type=Path)
    parser.add_argument("eyes", type=Path)
    parser.add_argument("--network", type=Path)
    o = parser.parse_args()
    if o.step == "tune":
        choices = tune(o.folder, o.eyes, o.network)
        CHOICES.write_text(json.dumps(choices, indent=1) + "\n", encoding="utf-8")
        print(json.dumps(choices, indent=1))
        return
    result = compare(o.folder, o.eyes, o.network, o.step)
    (S.RESULTS / "trackers.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
