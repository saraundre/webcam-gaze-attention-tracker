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
TEN_POINTS = 0.10


def sessions_of(p: A.Person, folder: Path, eyes: Path, network: Path, choices: dict) -> dict[str, T.Session]:
    c, n = choices[T.PIXELS], choices[T.NETWORK]
    return {
        T.LANDMARKS: T.run(p, p.features, T.LAND),
        T.PIXELS: T.run(p, T.load_eyes(eyes, folder, p), T.Setting(c["spread"], c["ridge"])),
        T.NETWORK: T.run(p, T.load_network(network, folder, p)[n["features"]], T.Setting(n["spread"], n["ridge"])),
    }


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
    corrected, pieces = {k: {} for k in KINDS}, {k: [] for k in KINDS}
    for p in T.people_of(o.folder, "test"):
        sessions, offset = sessions_of(p, o.folder, o.eyes, o.network, choices), T.eye_tracker_offset(p) / p.screen_cm[0]
        seen = np.isfinite(p.features[:, 0])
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
    out = dict(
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
