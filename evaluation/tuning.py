"""The choices made on the five tuning people, before the test people were touched.

    python -m evaluation.tuning landmarks/ results/tuning.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from gaze.calibration import DEFAULT_FEATURES, DEFAULT_RIDGE, fit
from gaze.dwell import Zones

from .evaluate import MAIN_POINTS, POINTS, TUNING, blocks, load, right_zone, run_person

RIDGES = (0.1, 0.3, 1.0, 3.0, 10.0)
MARGINS = (0.05, 0.10, 0.15, 0.20, 0.30)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("landmarks", type=Path)
    parser.add_argument("out", type=Path)
    options = parser.parse_args()
    people = [load(options.landmarks, name) for name in TUNING]
    table = {
        features: {
            str(points): {
                str(ridge): round(float(np.mean([run_person(p, features, points, ridge)["cm"] for p in people])), 3)
                for ridge in RIDGES
            }
            for points in POINTS
        }
        for features in ("iris", "iris+head", "everything")
    }
    floor = {str(n): round(float(np.mean([run_person(p, "floor", n)["cm"] for p in people])), 3) for n in POINTS}
    margins = {}
    for margin in MARGINS:
        each = []
        for p in people:
            target, estimate = [], []
            for _, first, later in blocks(p):
                rows = first[-MAIN_POINTS:]
                model = fit(p.matrix(rows, DEFAULT_FEATURES), p.target[rows], DEFAULT_FEATURES, DEFAULT_RIDGE)
                target.append(p.target[later])
                estimate.append(model.predict(p.matrix(later, DEFAULT_FEATURES)))
            each.append(right_zone(np.vstack(target), np.vstack(estimate), Zones(2, 2, margin)))
        right, off = np.mean(each, axis=0)
        margins[str(margin)] = {"right_2x2": round(float(right), 4), "called_off_screen": round(float(off), 4)}
    result = {"people": list(TUNING), "floor_cm": floor, "cm": table, "margin": margins}
    options.out.parent.mkdir(parents=True, exist_ok=True)
    options.out.write_text(json.dumps(result, indent=1), encoding="utf-8")
    for features, by_points in table.items():
        print(features, by_points)
    print("floor", floor, "\nmargin", margins)


if __name__ == "__main__":
    main()
