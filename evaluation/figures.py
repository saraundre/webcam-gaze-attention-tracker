"""Draw the figures of the README and the report, in a light and a dark version.

    python -m evaluation.figures results/results.json figures/
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np
from matplotlib import pyplot as plt

from gaze.dwell import OFF_SCREEN, Zones, summarise
from gaze.picture import attention_map
from gaze.tracker import Row

THEMES = {
    "light": dict(surface="#ffffff", ink="#191919", soft="#666666", grid="#e7e7e7", axis="#c2c2c2", main="#257de0", rest="#9c9c9c"),
    "dark": dict(surface="#191919", ink="#efefef", soft="#9c9c9c", grid="#303030", axis="#474747", main="#338ced", rest="#7a7a7a"),
}


def dots(rows: list[tuple[str, dict]], main: str, title: str, path: Path, theme: dict) -> None:
    """One row per condition: small dots are people, the line is the 95% interval, the large dot the mean."""
    figure, axis = plt.subplots(figsize=(8, 0.62 * len(rows) + 1.3), dpi=160)
    figure.patch.set_facecolor(theme["surface"])
    axis.set_facecolor(theme["surface"])
    for y, (label, r) in enumerate(rows):
        colour = theme["main"] if label == main else theme["rest"]
        values = np.array([p["cm"] for p in r["people"].values()])
        axis.scatter(values, np.full(len(values), y + 0.24), s=16, color=colour, alpha=0.75, lw=0)
        axis.plot([r["cm"]["low"], r["cm"]["high"]], [y - 0.08] * 2, color=colour, lw=2, solid_capstyle="round")
        axis.scatter([r["cm"]["mean"]], [y - 0.08], s=72, color=colour, edgecolor=theme["surface"], lw=2, zorder=3)
        axis.annotate(
            f"{r['cm']['mean']:.1f} cm", (r["cm"]["high"], y - 0.08), xytext=(9, 0), textcoords="offset points",
            va="center", fontsize=10, color=theme["ink"], fontweight="bold" if label == main else "normal",
        )
    axis.set_yticks(range(len(rows)), [label for label, _ in rows], fontsize=11, color=theme["ink"])
    axis.set_ylim(len(rows) - 0.45, -0.55)
    axis.set_xlim(0, max(max(p["cm"] for p in r["people"].values()) for _, r in rows) + 1.2)
    axis.set_xlabel("Distance between the estimated and the true point on the screen (cm)", fontsize=10, color=theme["soft"])
    axis.tick_params(axis="x", colors=theme["soft"], labelsize=10, length=0)
    axis.tick_params(axis="y", length=0)
    axis.grid(axis="x", color=theme["grid"], lw=0.8)
    axis.set_axisbelow(True)
    for side in ("top", "right", "left"):
        axis.spines[side].set_visible(False)
    axis.spines["bottom"].set_color(theme["axis"])
    axis.set_title(title, loc="left", x=0, fontsize=12, color=theme["ink"], pad=10)
    figure.savefig(path, bbox_inches="tight", facecolor=theme["surface"])
    plt.close(figure)


def simulated_session(path: Path) -> None:
    """An example of the program's picture, from a simulated minute of gaze."""
    rng = np.random.default_rng(4)
    rows, zones = [], Zones(2, 2)
    for centre, seconds in (((0.28, 0.3), 24), ((0.72, 0.28), 11), ((0.3, 0.75), 8), ((1.4, 0.5), 5), ((0.7, 0.72), 12)):
        for _ in range(seconds * 30):
            x, y = np.array(centre) + rng.normal(0, (0.06, 0.08))
            rows.append(Row(len(rows) / 30, zones.of(x, y), x, y))
    summary = summarise([r.seconds for r in rows], [r.state for r in rows], zones)
    assert summary[f"seconds_{OFF_SCREEN}"] > 4
    attention_map(rows, zones, summary, path, title="Simulated session, gaze on screen")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("results", type=Path)
    parser.add_argument("out", type=Path)
    options = parser.parse_args()
    options.out.mkdir(parents=True, exist_ok=True)
    r = json.loads(options.results.read_text(encoding="utf-8"))
    methods = [
        ("Always the same point", r["main"]["floor"]),
        ("Head only", r["main"]["head"]),
        ("Iris only", r["main"]["iris"]),
        ("Iris and head", r["main"]["iris+head"]),
    ]
    calibrations = [
        ("9 points", r["points"]["9"]),
        ("16 points", r["points"]["16"]),
        ("25 points", r["points"]["25"]),
        ("16 points, earlier day", r["previous_day"]),
    ]
    for name, theme in THEMES.items():
        dots(methods, "Iris and head", "Error of four methods, ten people", options.out / f"error_by_method_{name}.png", theme)
        dots(calibrations, "16 points", "Error by calibration, ten people", options.out / f"error_by_calibration_{name}.png", theme)
    simulated_session(options.out / "example_session.png")


if __name__ == "__main__":
    main()
