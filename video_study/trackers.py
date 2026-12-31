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
    seconds = [q["seconds"] for q in pieces]
    shift = np.array([np.average(g - t, axis=0, weights=w) for g, t, w in zip(guess, truth, seconds)])
    rows = []
    for k, (q, g, t, w) in enumerate(zip(pieces, guess, truth, seconds)):
        row = dict(task=f"{q['query']} {q['phase']}", shift_cm=(shift[k] * p.screen_cm).tolist(),
                   error_cm=float(np.average(np.linalg.norm((g - t) * p.screen_cm, axis=1), weights=w)))
        for a, half in enumerate(S.HALVES):
            true = float(A.share(t, w, a))
            row[half] = dict(truth=true, webcam=float(A.share(g, w, a)))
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


def load_network(folder: Path, p: A.Person) -> dict[str, np.ndarray]:
    """Direction of gaze in degrees, and the point in cm where that line meets the plane of the camera."""
    d = np.load(Path(folder) / f"{p.name}.npz")
    if len(d["times"]) != len(p.times):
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


def options(kind: str) -> list[tuple]:
    if kind == PIXELS:
        return [("grey values", Setting(255.0, r)) for r in RIDGES]
    return [(name, Setting(spread, r)) for name, spread in NETWORK_SPREAD.items() for r in RIDGES]


def mean_of(rows: list[dict], key: str) -> float:
    return float(np.mean([r[key] for r in rows if r[key] is not None]))


def gate(rows: list[dict]) -> dict:
    """Is the tracker good enough to be asked the main questions? The limits were written down before it was run."""
    follow = float(np.mean([r["follow"][0] for r in rows]))
    out = dict(left_out_cm=mean_of(rows, "left_out_cm"), constant_guess_cm=mean_of(rows, "constant_guess_cm"), follow_across=follow)
    return dict(out, passed=bool(out["left_out_cm"] < out["constant_guess_cm"] and follow >= 0.5))


def people_of(folder: Path, step: str) -> list[A.Person]:
    """The people the paper uses: a clean eye tracker, at least seven dots and one long enough piece."""
    names = json.loads((Path(folder) / f"rows_{step}.json").read_text(encoding="utf-8"))
    return [A.load(folder, r["name"]) for r in names]


def tune(folder: Path, eyes: Path, network: Path | None) -> dict:
    """The setting with the smallest distance from the dots at the end, on the first group only."""
    persons = people_of(folder, "tune")
    features = {PIXELS: [{"grey values": load_eyes(eyes, folder, p)} for p in persons]}
    if network:
        features[NETWORK] = [load_network(network, p) for p in persons]
    out = {LANDMARKS: dict(gate=gate([score(p, run(p, p.features, LAND)) for p in persons]))}
    for kind, sets in features.items():
        tried = []
        for name, setting in options(kind):
            ends = [run(p, f[name], setting) for p, f in zip(persons, sets)]
            far = [np.linalg.norm((s.end - s.end_dots) * p.screen_cm, axis=1).mean() for p, s in zip(persons, ends) if len(s.end) >= 7]
            tried.append(dict(features=name, ridge=setting.ridge, spread=setting.spread, end_cm=float(np.mean(far)), people=len(far)))
        best = min(tried, key=lambda t: t["end_cm"])
        rows = [score(p, run(p, f[best["features"]], Setting(best["spread"], best["ridge"]))) for p, f in zip(persons, sets)]
        out[kind] = dict(best, gate=gate(rows), tried=tried)
        if kind == PIXELS:
            out[PLAIN] = dict(gate=gate([score(p, run(p, f["grey values"], WEBGAZER)) for p, f in zip(persons, sets)]))
    return out


def rank(pairs: list) -> float:
    from scipy.stats import rankdata

    a = np.array(pairs)
    return X.correlation(np.c_[rankdata(a[:, 0]), rankdata(a[:, 1])]) if len(a) else np.nan


def summary(rows: dict[str, list[dict]], offset: dict[str, float]) -> dict:
    """Every tracker on its own, against the first one, and how far their shifts agree."""
    out, error, shift, end = {}, {}, {}, {}
    for kind, people in rows.items():
        block = dict(people=len(people), pieces=sum(len(p["pieces"]) for p in people))
        for half in S.HALVES:
            miss = {p["name"]: [abs(q[half]["webcam"] - q[half]["truth"]) for q in p["pieces"]] for p in people}
            freed = {p["name"]: [abs(q[half]["without_shift"] - q[half]["truth"]) for q in p["pieces"] if "without_shift" in q[half]] for p in people}
            error[kind, half] = miss
            block[half] = dict(
                error=S.over_people(miss), median_person=float(np.median([np.mean(v) for v in miss.values()])),
                signed=S.over_people({p["name"]: [q[half]["webcam"] - q[half]["truth"] for q in p["pieces"]] for p in people}),
                without_shift=S.over_people(freed),
                gain_without_shift=S.over_people({n: [np.mean(freed[n]) - np.mean(miss[n])] for n in miss if freed[n]}),
            )
        for a, side in enumerate(("across", "down")):
            groups = [np.array([q["shift_cm"][a] for q in p["pieces"]]) for p in people]
            shift[kind, side] = {p["name"]: float(g.mean()) for p, g in zip(people, groups)}
            end[kind, side] = {p["name"]: p["end_shift_cm"][a] for p in people if p["end_shift_cm"]}
            block[side] = dict(
                repeatability=X.with_interval(groups, X.repeatability), sd_between_people_cm=float(np.std(list(shift[kind, side].values()), ddof=1)),
                follow=S.over_people({p["name"]: [p["follow"][a]] for p in people}),
            )
        block["error_cm"] = S.over_people({p["name"]: [q["error_cm"] for q in p["pieces"]] for p in people})
        block["left_out_cm"] = S.over_people({p["name"]: [p["left_out_cm"]] for p in people})
        block["constant_guess_cm"] = S.over_people({p["name"]: [p["constant_guess_cm"]] for p in people})
        block["end_cm"] = S.over_people({p["name"]: [p["end_cm"]] for p in people if p["end_cm"] is not None})
        block["stretches"] = {
            str(n): {k: S.over_people({p["name"]: [p["stretches"][str(n)][i]] for p in people if str(n) in p["stretches"]}) for i, k in enumerate(("measured", "mixed"))}
            for n in S.STRETCHES if sum(str(n) in p["stretches"] for p in people) >= 5
        }
        first, last = str(S.STRETCHES[0]), str(S.STRETCHES[-1])
        long_enough = [p for p in people if last in p["stretches"]]
        block["longest_minus_shortest_stretch"] = {
            k: S.over_people({p["name"]: [p["stretches"][last][i] - p["stretches"][first][i]] for p in long_enough}) for i, k in enumerate(("measured", "mixed"))
        } if long_enough else {}
        block["same_people_by_length"] = {n: S.over_people({p["name"]: [p["stretches"][n][0]] for p in long_enough}) for n in (first, last)} if long_enough else {}
        out[kind] = block
    worst = sorted(error[LANDMARKS, "left"], key=lambda n: -np.mean(error[LANDMARKS, "left"][n]))[:LARGEST]
    for kind in rows:
        if kind == LANDMARKS:
            continue
        for half in S.HALVES:
            mine, first = error[kind, half], error[LANDMARKS, half]
            out[kind][half]["error_minus_landmarks"] = S.over_people({n: [np.mean(mine[n]) - np.mean(first[n])] for n in mine})
        few = {n: v for n, v in error[kind, "left"].items() if n not in worst}
        out[kind]["left"]["error_without_the_four"] = S.over_people(few)
    out[LANDMARKS]["left"]["error_without_the_four"] = S.over_people({n: v for n, v in error[LANDMARKS, "left"].items() if n not in worst})
    kinds, agree = [k for k in rows if k not in (PLAIN, AVERAGE)], {}
    for i, one in enumerate(kinds):
        for two in kinds[i + 1 :]:
            for side in ("across", "down"):
                a, b = shift[one, side], shift[two, side]
                e, f = end[one, side], end[two, side]
                entry = dict(
                    everyone=X.with_interval([(a[n], b[n]) for n in a], rank),
                    without_the_four=X.with_interval([(a[n], b[n]) for n in a if n not in worst], rank),
                    at_the_dots_at_the_end=X.with_interval([(e[n], f[n]) for n in e if n in f], rank),
                    most_possible=float(np.sqrt(np.prod([max(out[k][side]["repeatability"]["value"], 0) for k in (one, two)]))),
                )
                if side == "across":
                    entry["with_the_eye_tracker_corrected"] = X.with_interval([(a[n] + offset[n], b[n] + offset[n]) for n in a], rank)
                agree[f"{one} and {two}, {side}"] = entry
    out["agreement_of_shifts"] = agree
    out["disagreement_as_a_warning"] = {
        f"{one} and {two}": warning(rows, one, two, error, worst) for i, one in enumerate(kinds) for two in kinds[i + 1 :]
    }
    return out


def warning(rows: dict, one: str, two: str, error: dict, worst: list[str]) -> dict:
    """Does a difference between two trackers' left shares tell whose share is far off? It needs no eye tracker."""
    apart = {p["name"]: float(np.mean([abs(a["left"]["webcam"] - b["left"]["webcam"]) for a, b in zip(p["pieces"], q["pieces"])])) for p, q in zip(rows[one], rows[two])}
    out = dict(apart=S.over_people({n: [v] for n, v in apart.items()}))
    for kind in (one, two, AVERAGE):
        pairs = {n: (apart[n], float(np.mean(error[kind, "left"][n]))) for n in apart}
        out[kind] = dict(
            everyone=X.with_interval(list(pairs.values()), rank), without_the_four=X.with_interval([v for n, v in pairs.items() if n not in worst], rank),
        )
    order = sorted(apart, key=lambda n: -apart[n])
    out["place_of_the_four"] = sorted(order.index(n) + 1 for n in worst)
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
    offset = {}
    for p in people_of(folder, step):
        offset[p.name] = eye_tracker_offset(p)
        grey, c = load_eyes(eyes, folder, p), choices[PIXELS]
        sessions = {LANDMARKS: run(p, p.features, LAND), PIXELS: run(p, grey, Setting(c["spread"], c["ridge"])), PLAIN: run(p, grey, WEBGAZER)}
        if network:
            c = choices[NETWORK]
            sessions[NETWORK] = run(p, load_network(network, p)[c["features"]], Setting(c["spread"], c["ridge"]))
        sessions[AVERAGE] = average([sessions[k] for k in (LANDMARKS, PIXELS, NETWORK) if k in sessions])
        for kind, s in sessions.items():
            rows.setdefault(kind, []).append(score(p, s))
    (Path(eyes) / f"rows_trackers_{step}.json").write_text(json.dumps(rows), encoding="utf-8")
    return summary(rows, offset)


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
