"""Looks at the three trackers after the answers to question 8 were known. Nothing here was planned as a test.

    python -m video_study.trackers_extra NPZ_FOLDER EYES_FOLDER NETWORK_FOLDER

Reads the rows written by `video_study.trackers test`.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import replace
from pathlib import Path

import numpy as np

from . import analyse as A
from . import extra as X
from . import study as S
from . import trackers as T

KINDS = (T.LANDMARKS, T.PIXELS, T.NETWORK)
DIRECTION = "network, direction of the gaze only"
HEAD_HELD = "network, head held at its place during the nine dots"
WITH_HEAD = "landmarks with the position of the head"
HEAD_SPREAD = 5.0  # cm, the same as for the network
TEN_POINTS = 0.10


def sessions_of(p: A.Person, folder: Path, eyes: Path, network: Path, choices: dict) -> dict[str, T.Session]:
    c, n = choices[T.PIXELS], choices[T.NETWORK]
    return {
        T.LANDMARKS: T.run(p, p.features, T.LAND),
        T.PIXELS: T.run(p, T.load_eyes(eyes, folder, p), T.Setting(c["spread"], c["ridge"])),
        T.NETWORK: T.run(p, T.load_network(network, folder, p)[n["features"]], T.Setting(n["spread"], n["ridge"])),
    }


def head_position(p: A.Person, folder: Path, network: Path, choices: dict) -> tuple[dict[str, T.Session], float]:
    """How much of the network's gain comes from knowing where the head is?

    The network without it, the network with the head held still, and our program
    with it. Also how far in cm the head's usual place in the tasks lies from its
    place during the nine dots.
    """
    alone = min((c for c in choices[T.NETWORK]["tried"] if c["features"] == "direction"), key=lambda c: c["end_cm"])
    d = np.load(network / f"{p.name}.npz")
    order = np.argsort(d["times"], kind="stable")
    place, g = d["place_cm"][order].astype(float), d["direction"][order].astype(float)
    dots = np.zeros(len(p.times), bool)
    for t in p.clicks[:, 0]:
        dots |= (p.times >= t + A.CLICK_WINDOW[0]) & (p.times <= t + A.CLICK_WINDOW[1])
    still = np.median(place[dots & (p.task == "dot_test") & np.isfinite(p.features[:, 0])], axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        held = still[:2] + g[:, :2] * (still[2] / -g[:, 2])[:, None]
    n, tasks = choices[T.NETWORK], ~np.isin(p.task, ("dot_test", "dot_test_final")) & np.isfinite(p.features[:, 0])
    moved = float(np.linalg.norm(np.median(place[tasks], axis=0) - still))
    return {
        HEAD_HELD: T.run(p, held, T.Setting(n["spread"], n["ridge"])),
        DIRECTION: T.run(p, T.load_network(network, folder, p)["direction"], T.Setting(alone["spread"], alone["ridge"])),
        WITH_HEAD: T.run(p, np.c_[p.features, place], T.Setting((*T.LAND.spread, *[HEAD_SPREAD] * 3), T.LAND.ridge)),
    }, moved


def differences(one: list[dict], two: list[dict], half: str) -> dict:
    """Error of the first tracker minus that of the second, over people."""
    def errors(people):
        return {p["name"]: np.mean([abs(q[half]["webcam"] - q[half]["truth"]) for q in p["pieces"]]) for p in people}

    a, b = errors(one), errors(two)
    return S.over_people({n: [a[n] - b[n]] for n in a})


def described(people: list[dict], rows: dict) -> dict:
    several = [(np.array(list(v.values())), np.array(T.slopes(people, 0)[n])) for n, v in T.middles(people, 0).items() if len(v) > 1]
    errors = {h: {p["name"]: [abs(q[h]["webcam"] - q[h]["truth"]) for q in p["pieces"]] for p in people} for h in S.HALVES}
    return dict(
        {f"{h}_error": S.over_people(errors[h]) for h in S.HALVES}, median_person=float(np.median([np.mean(v) for v in errors["left"].values()])),
        people_off_by_more_than_ten_points=int(sum(np.mean(v) > TEN_POINTS for v in errors["left"].values())),
        lasting_shift_cm=X.with_interval(several, T.in_true_gaze),
        **{f"{h}_error_minus_{name}": differences(people, rows[kind], h) for h in S.HALVES for name, kind in (("landmarks", T.LANDMARKS), ("network", T.NETWORK))},
    )


def at_the_end_dots(p: A.Person, points: np.ndarray) -> dict[tuple, float]:
    """Distance in cm from every dot of the final test, for gaze points given at each frame."""
    found, dots = A.end_points(replace(p, features=points))
    return {tuple(d): float(np.linalg.norm((f - d) * p.screen_cm)) for f, d in zip(found, dots)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for name in ("folder", "eyes", "network"):
        parser.add_argument(name, type=Path)
    o = parser.parse_args()
    choices = json.loads(T.CHOICES.read_text(encoding="utf-8"))
    rows = json.loads((o.eyes / "rows_trackers_test.json").read_text(encoding="utf-8"))
    ends = {k: {} for k in ("eye tracker", *KINDS)}
    most, wrong = ({k: {a: {} for a in X.AREAS} for k in KINDS} for _ in range(2))
    moved, head = [], {DIRECTION: [], HEAD_HELD: [], WITH_HEAD: []}
    corrected, pieces = {k: {} for k in KINDS}, {k: [] for k in KINDS}
    for p in T.people_of(o.folder, "test"):
        sessions, offset = sessions_of(p, o.folder, o.eyes, o.network, choices), T.eye_tracker_offset(p) / p.screen_cm[0]
        seen = np.isfinite(p.features[:, 0])
        versions, far = head_position(p, o.folder, o.network, choices)
        moved.append(far)
        for k, s in versions.items():
            head[k].append(T.score(p, s))
        far = {"eye tracker": at_the_end_dots(p, np.where(seen[:, None], p.tobii, np.nan)), **{k: at_the_end_dots(p, s.points) for k, s in sessions.items()}}
        both = set.intersection(*(set(v) for v in far.values()))
        if len(both) >= 7:
            for k, v in far.items():
                ends[k][p.name] = [v[d] for d in both]
        for k, s in sessions.items():
            found = [(s.points[q["rows"]], p.tobii[q["rows"]], q["seconds"]) for q in A.pieces(replace(p, features=s.points))]
            for name, grid in X.AREAS.items():
                pairs = [(X.shares_of_areas(g, w, *grid), X.shares_of_areas(t, w, *grid)) for g, t, w in found]
                most[k][name][p.name] = [float(abs(a - b)[b.argmax()]) for a, b in pairs]
                wrong[k][name][p.name] = [float(abs(a - b).sum() / 2) for a, b in pairs]
            corrected[k][p.name] = [float(abs(A.share(g, w, 0) - A.share(t - [offset, 0], w, 0))) for g, t, w in found]
            pieces[k] += [float(abs(A.share(g, w, 0) - A.share(t, w, 0))) for g, t, w in found]
    error = {k: T.left_errors(rows[k]) for k in KINDS}
    worst = sorted(error[T.LANDMARKS], key=lambda n: -error[T.LANDMARKS][n])[: T.LARGEST]
    shifts = {k: [np.mean(list(v.values())) / np.mean([np.mean(s) for s in T.slopes(rows[k], 0).values()]) for v in T.middles(rows[k], 0).values()] for k in KINDS}
    out = dict(
        position_of_the_head={k: described(v, rows) for k, v in head.items()},
        head_moved_cm_median_and_quartiles=[float(np.quantile(moved, q)) for q in (0.5, 0.25, 0.75)],
        people_with_a_shift_within_one_cm={k: [int(sum(abs(x) < T.ONE_CM for x in v)), len(v)] for k, v in shifts.items()},
        distance_from_the_end_dots_cm={k: S.over_people(v) for k, v in ends.items()},
        median_person_at_the_end_dots_cm={k: float(np.median([np.mean(d) for d in v.values()])) for k, v in ends.items()},
        error_of_the_area_looked_at_most={k: {a: S.over_people(d) for a, d in v.items()} for k, v in most.items()},
        time_put_into_a_wrong_area={k: {a: S.over_people(d) for a, d in v.items()} for k, v in wrong.items()},
        left_error_with_the_eye_tracker_corrected={k: S.over_people(v) for k, v in corrected.items()},
        left_error_of_pieces={k: {str(q): float(np.quantile(v, q)) for q in (0.5, 0.9, 0.95, 1.0)} for k, v in pieces.items()},
        people_off_by_more_than_ten_points={k: int(sum(v > TEN_POINTS for v in e.values())) for k, e in error.items()},
        largest_error_of_a_person={k: max(e.values()) for k, e in error.items()},
        people_closer_than_with_our_tracker={k: int(sum(error[k][n] < error[T.LANDMARKS][n] for n in error[k])) for k in KINDS[1:]},
        the_four_with_the_largest_errors=[{k: error[k][n] for k in KINDS} for n in worst],
        without_the_four={k: S.over_people({n: [v] for n, v in e.items() if n not in worst}) for k, e in error.items()},
    )
    (S.RESULTS / "trackers_extra.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
