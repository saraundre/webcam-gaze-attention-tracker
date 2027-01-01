"""Figures of the paper from the saved results.

    python -m video_study.figures test NPZ_FOLDER figures/ [--trackers ROWS_FILE]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np
from matplotlib import pyplot as plt

from . import study as S
from . import trackers as T

INK, SOFT, GRID, AXIS, MAIN, REST, WARM = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#257de0", "#9c9c9c", "#d9622b"


def _clean(axis, grid="y") -> None:
    axis.grid(axis=grid, color=GRID, lw=0.8)
    axis.set_axisbelow(True)
    axis.tick_params(colors=SOFT, labelsize=9.5, length=0)
    for side in ("top", "right"):
        axis.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        axis.spines[side].set_color(AXIS)


def _save(figure, path: Path) -> None:
    figure.savefig(path, bbox_inches="tight", facecolor="white", dpi=200)
    plt.close(figure)


def _label(axis, title, x=None, y=None) -> None:
    axis.set_title(title, loc="left", fontsize=10.5, color=INK, pad=8)
    if x:
        axis.set_xlabel(x, fontsize=9.5, color=SOFT)
    if y:
        axis.set_ylabel(y, fontsize=9.5, color=SOFT)


def stretches(result: dict, extra: dict | None, path: Path) -> None:
    data = {k: dict(v) for k, v in result["stretches_same_people"].items()}
    lines = [("measured", MAIN, "Measured"), ("mixed", REST, "Lasting shift removed, moments shuffled")]
    if extra:
        for k, v in extra["shift"]["error_by_length_without_the_shift"].items():
            data[k]["still"] = v
        lines.insert(1, ("still", WARM, "Lasting shift removed"))
    x = [int(k) for k in data]
    figure, axis = plt.subplots(figsize=(6.2, 3.5))
    for key, colour, label in lines:
        mean, low, high = (100 * np.array([data[str(k)][key][v] for k in x]) for v in ("mean", "low", "high"))
        axis.fill_between(x, low, high, color=colour, alpha=0.15, lw=0)
        axis.plot(x, mean, color=colour, lw=2, marker="o", ms=6, mec="white", mew=1.5)
        axis.annotate(label, (x[-1], mean[-1]), xytext=(9, 0), textcoords="offset points", va="center", fontsize=9.5, color=INK)
    axis.set_xscale("log")
    axis.set_xticks(x, [str(k) for k in x])
    axis.minorticks_off()
    axis.set_ylim(0, None)
    axis.set_xlim(9, 340)
    _clean(axis)
    _label(axis, "Error of the left-half share by length of recording", "Seconds of gaze", "Error (percentage points)")
    _save(figure, path)


def agreement(people: list[dict], path: Path) -> None:
    figure, axes = plt.subplots(2, 2, figsize=(6.6, 6.6), sharex=True, sharey=True)
    for row, (half, name) in enumerate((("left", "Left half"), ("top", "Top half"))):
        for column, phase in enumerate(("reading", "writing")):
            axis = axes[row, column]
            pairs = 100 * np.array([(q[half]["truth"], q[half]["webcam"]) for p in people for q in p["pieces"] if q["phase"] == phase])
            axis.plot([0, 100], [0, 100], color=AXIS, lw=1)
            axis.scatter(*pairs.T, s=26, color=MAIN, alpha=0.65, edgecolor="white", lw=0.6, clip_on=False, zorder=3)
            _clean(axis, "both")
            axis.set_xlim(0, 100)
            axis.set_ylim(0, 100)
            axis.set_aspect("equal")
            _label(axis, f"{name}, {phase}", "Eye tracker (% of time)" if row else None, None if column else "Webcam (% of time)")
    figure.tight_layout()
    _save(figure, path)


def error_bars(people: list[dict], choices: dict, path: Path) -> None:
    """The narrow bar is centred on the webcam's share here, so that only its width is judged."""
    kinds = (("new error at every point", "Errors treated as independent"), ("personal, scaled", "Errors shared by the session"))
    figure, axes = plt.subplots(1, 2, figsize=(7.6, 4.6), sharey=True)
    entries = [q["left"] for p in people for q in p["pieces"]]
    entries.sort(key=lambda e: (e["truth"], e["webcam"]))
    for axis, (kind, title) in zip(axes, kinds):
        missed = 0
        for y, e in enumerate(entries):
            bar = S.bars_of(e, choices["left"])[kind]
            if kind == "new error at every point":
                half = (bar[1] - bar[0]) / 2
                bar = [e["webcam"] - half, e["webcam"] + half]
            low, high = max(bar[0] - S.TOLERANCE, 0), min(bar[1] + S.TOLERANCE, 1)
            holds = low <= e["truth"] <= high
            missed += not holds
            axis.plot([100 * low, 100 * high], [y, y], color=MAIN if holds else WARM, lw=1.1, alpha=0.8, solid_capstyle="butt")
        axis.scatter([100 * e["truth"] for e in entries], range(len(entries)), s=5, color=INK, zorder=3)
        _clean(axis, "x")
        axis.set_yticks([])
        axis.spines["left"].set_visible(False)
        axis.set_xlim(0, 100)
        _label(axis, f"{title}\n{missed} of {len(entries)} bars miss the eye tracker", "Share of time in the left half (%)")
    handles = [
        plt.Line2D([], [], color=MAIN, lw=2, label="95% bar holds the eye tracker's share"),
        plt.Line2D([], [], color=WARM, lw=2, label="95% bar misses it"),
        plt.Line2D([], [], color=INK, lw=0, marker="o", ms=3, label="Eye tracker"),
    ]
    figure.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=9, labelcolor=INK, bbox_to_anchor=(0.5, -0.05))
    figure.tight_layout()
    _save(figure, path)


def repair(people: list[dict], result: dict, path: Path) -> None:
    figure, axes = plt.subplots(1, 2, figsize=(6.4, 3.8), sharey=True)
    for axis, (half, name) in zip(axes, (("left", "Left half"), ("top", "Top half"))):
        for p in people:
            some = [q for q in p["pieces"] if "both" in q]
            if some:
                before = 100 * np.mean([abs(q[half]["webcam"] - q[half]["truth"]) for q in some])
                after = 100 * np.mean([abs(q["both"][half]["webcam"] - q["both"][half]["truth"]) for q in some])
                axis.plot([0, 1], [before, after], color=REST, lw=1, alpha=0.7, marker="o", ms=3.5, mew=0)
        r = result["repair"][half]
        for x, key in ((0, "start_only"), (1, "both")):
            axis.plot([x, x], [100 * r[key]["low"], 100 * r[key]["high"]], color=MAIN, lw=2.5, solid_capstyle="round", zorder=4)
            axis.annotate(f"{100 * r[key]['mean']:.1f}", (x, 100 * r[key]["mean"]), xytext=(-9 if x == 0 else 9, 0), textcoords="offset points",
                          ha="right" if x == 0 else "left", va="center", fontsize=10, fontweight="bold", color=INK)
        axis.plot([0, 1], [100 * r["start_only"]["mean"], 100 * r["both"]["mean"]], color=MAIN, lw=2.5, marker="o", ms=8, mec="white", mew=1.5, zorder=5)
        axis.set_xticks([0, 1], ["Dots at\nthe start", "Dots at the start\nand the end"])
        axis.set_xlim(-0.45, 1.45)
        _clean(axis)
        _label(axis, name, None, "Error of the share (percentage points)" if half == "left" else None)
    axes[0].set_ylim(0, None)
    figure.tight_layout()
    _save(figure, path)


def same_people(rows: dict, result: dict, path: Path) -> None:
    """Each person's average sideways offset with our tracker against that with another one, in cm of true gaze."""
    offset = {k: {n: np.mean(list(v.values())) / result[k]["across"]["slope"]["mean"] for n, v in T.middles(rows[k], 0).items()} for k in (T.LANDMARKS, T.PIXELS, T.NETWORK)}
    first, errors = offset.pop(T.LANDMARKS), T.left_errors(rows[T.LANDMARKS])
    worst = sorted(errors, key=lambda n: -errors[n])[: T.LARGEST]
    reach = 1.1 * max(abs(v) for d in (first, *offset.values()) for v in d.values())
    figure, axes = plt.subplots(1, 2, figsize=(7.1, 3.9), sharey=True)
    for axis, name, d in zip(axes, ("Eye pixels", "Neural network"), offset.values()):
        axis.axhline(0, color=AXIS, lw=1)
        axis.axvline(0, color=AXIS, lw=1)
        axis.plot([-reach, reach], [-reach, reach], color=REST, lw=1, ls=(0, (4, 3)))
        for few, colour in ((False, MAIN), (True, WARM)):
            group = [n for n in first if n in d and (n in worst) == few]
            label = "The four people with the largest errors with our program" if few else f"The other {len(group)} people"
            axis.scatter([first[n] for n in group], [d[n] for n in group], s=46, color=colour, edgecolor="white", lw=1, zorder=3, label=label)
        axis.set_xlim(-reach, reach)
        axis.set_ylim(-reach, reach)
        axis.set_aspect("equal")
        axis.set_xticks([-5, 0, 5])
        axis.set_yticks([-5, 0, 5])
        _clean(axis, "both")
        _label(axis, name, "Shift with our program (cm)", "Shift with the other tracker (cm)" if axis is axes[0] else None)
    handles, labels = axes[0].get_legend_handles_labels()
    figure.tight_layout()
    figure.legend(handles, labels, loc="upper center", ncol=2, frameon=False, fontsize=9.5, bbox_to_anchor=(0.5, 0.02))
    _save(figure, path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("tune", "test"))
    parser.add_argument("folder", type=Path, help="folder with the npz files and the rows written by the study")
    parser.add_argument("out", type=Path)
    parser.add_argument("--trackers", type=Path, help="the rows written by video_study.trackers test")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    result = json.loads((S.RESULTS / f"dwell_{args.step}.json").read_text(encoding="utf-8"))
    people = json.loads((args.folder / f"rows_{args.step}.json").read_text(encoding="utf-8"))
    extra = json.loads((S.RESULTS / "dwell_extra.json").read_text(encoding="utf-8")) if args.step == "test" else None
    stretches(result, extra, args.out / "dwell_length.png")
    agreement(people, args.out / "dwell_agreement.png")
    error_bars(people, result["choices"], args.out / "dwell_error_bars.png")
    repair(people, result, args.out / "dwell_repair.png")
    if args.trackers:
        rows = json.loads(args.trackers.read_text(encoding="utf-8"))
        same_people(rows, json.loads((S.RESULTS / "trackers.json").read_text(encoding="utf-8")), args.out / "dwell_other_trackers.png")


if __name__ == "__main__":
    main()
