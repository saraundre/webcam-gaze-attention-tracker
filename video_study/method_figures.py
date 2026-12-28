"""Drawings for the method section of the paper. The gaze points in them are simulated; no person of the dataset is shown.

    python -m video_study.method_figures canonical_face_model.obj figures/

The generic face shape belongs to MediaPipe (Apache License 2.0):
https://github.com/google-ai-edge/mediapipe/tree/master/mediapipe/modules/face_geometry/data
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np
from matplotlib import patches
from matplotlib import pyplot as plt
from matplotlib.collections import LineCollection

from .figures import AXIS, INK, MAIN, REST, SOFT, WARM, _save

WIDTH, HEIGHT = 16.0, 9.0  # the drawn screen
SCREEN_CM = 53.0  # width of a 24-inch screen
SHIFT_CM = 2.6  # how much the webcam's sideways shift differed between people (standard deviation, section 2 of the paper)
EYE = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
OTHER_EYE = [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466]


def read_face(path: Path) -> tuple[np.ndarray, np.ndarray]:
    points, edges = [], set()
    for line in path.read_text().splitlines():
        part = line.split()
        if part[:1] == ["v"]:
            points.append([float(v) for v in part[1:4]])
        elif part[:1] == ["f"]:
            a, b, c = (int(p.split("/")[0]) - 1 for p in part[1:4])
            edges |= {tuple(sorted(e)) for e in ((a, b), (b, c), (a, c))}
    return np.array(points), np.array(sorted(edges))


def turned(points: np.ndarray, yaw: float = 0, pitch: float = 0) -> np.ndarray:
    y, p = np.radians([yaw, pitch])
    around = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]])
    over = np.array([[1, 0, 0], [0, np.cos(p), -np.sin(p)], [0, np.sin(p), np.cos(p)]])
    return points @ (over @ around).T


def mesh(axis, points, edges, centre=(0, 0), scale=1.0, dots=True) -> np.ndarray:
    xy = points[:, :2] * scale + centre
    axis.add_collection(LineCollection(xy[edges], color="#c9d6e6", lw=0.45, zorder=2))
    if dots:
        axis.scatter(*xy.T, s=1.6, color="#7d93ad", lw=0, zorder=3)
    return xy


def panel(axis, number, title, note, x=(0, WIDTH), y=(-0.9, HEIGHT)) -> None:
    axis.set_xlim(*x)
    axis.set_ylim(*y)
    axis.set_aspect("equal")
    axis.axis("off")
    axis.set_title(f"{number}  {title}" if number else title, loc="left", fontsize=10.5, color=INK, pad=6)
    axis.text(x[0], y[0] + 0.03 * (y[1] - y[0]), note, fontsize=8.8, color=SOFT, va="top", linespacing=1.35)


def screen(axis, left_half=False) -> None:
    axis.add_patch(patches.Rectangle((0, 0), WIDTH, HEIGHT, fc="white", ec=AXIS, lw=1.4, zorder=1))
    if left_half:
        axis.add_patch(patches.Rectangle((0, 0), WIDTH / 2, HEIGHT, fc="#e9f1fb", ec="none", zorder=0.9))
        axis.patches[0].set_facecolor("none")
        axis.plot([WIDTH / 2] * 2, [0, HEIGHT], color=AXIS, lw=1, ls=(0, (4, 3)), zorder=1.1)


def arrow(axis, start, end, colour=INK, both=False, lw=1.3, size=9) -> None:
    axis.annotate("", end, start, arrowprops=dict(arrowstyle="<|-|>" if both else "-|>", color=colour, lw=lw, mutation_scale=size, shrinkA=0, shrinkB=0), zorder=6)


def reading(rng, n=90) -> np.ndarray:
    """Simulated gaze: most of the time in a column of text on the left, some at pictures on the right."""
    left = rng.random(n) < 0.62
    x = np.where(left, rng.uniform(1.6, 9.2, n), rng.uniform(10.2, 14.6, n))
    y = np.where(left, rng.integers(1, 8, n) * 1.0 + 0.5, rng.normal(5, 1.3, n)) + rng.normal(0, 0.12, n)
    return np.c_[x, np.clip(y, 0.5, HEIGHT - 0.5)]


def steps(face: tuple[np.ndarray, np.ndarray], path: Path) -> None:
    points, edges = face
    points = points - (points.max(0) + points.min(0)) / 2
    rng = np.random.default_rng(4)
    figure, axes = plt.subplots(3, 2, figsize=(7.4, 8.7))
    figure.subplots_adjust(wspace=0.12, hspace=0.46, left=0.01, right=0.99)

    # 1. the picture of the webcam with the points of the face model
    axis = axes[0, 0]
    panel(axis, 1, "Find the face", "MediaPipe marks 478 points on the face\nin every webcam frame.")
    axis.add_patch(patches.FancyBboxPatch((0, 0.2), 11.6, 8.6, boxstyle="round,pad=0,rounding_size=0.35", fc="#f6f7f9", ec=AXIS, lw=1.2, zorder=1))
    xy = mesh(axis, points, edges, (5.8, 4.5), 0.46)
    for ring in (EYE, OTHER_EYE):
        axis.add_patch(patches.Polygon(xy[ring], fc="white", ec=MAIN, lw=1.1, zorder=4))
        axis.add_patch(patches.Circle(xy[ring].mean(0), 0.19, color=MAIN, zorder=5))

    # 2. the five numbers
    axis = axes[0, 1]
    panel(axis, 2, "Reduce it to five numbers", "Three from the eyes (average of both),\ntwo from the turn of the head.")
    ring = points[EYE, :2] - points[EYE, :2].mean(0)
    ring = ring * (7.6 / np.ptp(ring[:, 0])) * [1, 1.6] + [5.4, 5.6]
    a, b, centre = ring[0], ring[8], (ring[0] + ring[8]) / 2
    along = (b - a) / np.linalg.norm(b - a)
    down = np.array([along[1], -along[0]])
    iris = centre + 1.5 * along + 0.62 * down
    lids = patches.Polygon(ring, closed=True, fc="white", ec=INK, lw=1.4, zorder=3)
    axis.add_patch(lids)
    disc = patches.Circle(iris, 1.25, fc="#d5e5f9", ec=MAIN, lw=1.2, zorder=3.1)
    axis.add_patch(disc)
    disc.set_clip_path(lids)
    axis.plot(*np.c_[a, b], color=REST, lw=1, ls=(0, (3, 3)), zorder=3.2)
    axis.scatter(*centre, s=12, color=REST, zorder=7)
    axis.scatter(*iris, s=20, color=MAIN, zorder=7)
    corner = centre + 1.5 * along
    arrow(axis, centre, corner, MAIN, size=8)
    arrow(axis, corner, iris, WARM, size=6)
    axis.annotate("iris across", centre + 0.8 * along, (centre[0] - 1.9, 2.7), ha="center", va="top", fontsize=8.8, color=INK, arrowprops=dict(arrowstyle="-", color=MAIN, lw=0.9, shrinkA=0, shrinkB=1), zorder=8)
    axis.annotate("iris down", (corner + iris) / 2, (iris[0] + 1.5, 2.7), ha="center", va="top", fontsize=8.8, color=INK, arrowprops=dict(arrowstyle="-", color=WARM, lw=0.9, shrinkA=0, shrinkB=1), zorder=8)
    x = ring[:, 0].min() - 0.55
    arrow(axis, (x, ring[4, 1]), (x, ring[12, 1]), INK, both=True)
    axis.text(x - 0.15, ring[12, 1] + 0.3, "lids open", ha="left", va="bottom", fontsize=8.8, color=INK)
    for k, (yaw, pitch, name) in enumerate(((32, 0, "head sideways"), (0, 24, "head up or down"))):
        middle = np.array([13.3, 6.6 - 4.4 * k])
        mesh(axis, turned(points, yaw, pitch), edges, middle, 0.175, dots=False)
        if k == 0:
            arrow(axis, middle + [-1.8, 1.85], middle + [1.8, 1.85], INK, both=True)
        else:
            arrow(axis, middle + [2.0, -1.4], middle + [2.0, 1.4], INK, both=True)
        axis.text(middle[0], middle[1] - 1.62, name, ha="center", va="top", fontsize=8.8, color=INK)

    # 3. the nine dots
    axis = axes[1, 0]
    panel(axis, 3, "Calibrate on nine dots", "The person clicks on each dot. The frames from\n0.8 to 0.2 seconds before the click are used.")
    screen(axis)
    grid = [(x, y) for y in (7.9, 4.5, 1.1) for x in (1.2, 8, 14.8)]
    axis.scatter(*np.array(grid).T, s=42, color="white", ec=INK, lw=1.2, zorder=3)
    axis.scatter(*grid[1], s=60, color=WARM, zorder=4)
    axis.add_patch(patches.Polygon(np.array([[0, 0], [0, -1.15], [0.27, -0.9], [0.47, -1.32], [0.68, -1.22], [0.49, -0.82], [0.84, -0.82]]) + [8.05, 7.82], fc=INK, ec="white", lw=0.8, zorder=5))
    line = 2.55
    axis.plot([3.0, 13.0], [line, line], color=AXIS, lw=1.2, zorder=3)
    zero, second = 12.0, 8.0
    axis.add_patch(patches.Rectangle((zero - 0.8 * second, line - 0.28), 0.6 * second, 0.56, fc="#cfe1f8", ec="none", zorder=3.1))
    for t in np.arange(-1.05, 0.06, 0.1):
        used = -0.8 <= t <= -0.2
        axis.plot([zero + t * second] * 2, [line - 0.28, line + 0.28], color=MAIN if used else REST, lw=1.5 if used else 0.8, zorder=3.2)
    axis.scatter(zero, line, s=42, color=WARM, zorder=4)
    axis.text(zero, line + 0.42, "click", ha="center", fontsize=8.8, color=INK)
    axis.text(zero - 0.5 * second, line + 0.42, "frames used", ha="center", fontsize=8.8, color=INK)

    # 4. the regression
    axis = axes[1, 1]
    panel(axis, 4, "Learn the link", "A ridge regression turns the five numbers\ninto a point on the screen.")
    names = ("iris across", "iris down", "lids open", "head sideways", "head up or down")
    for k, name in enumerate(names):
        y = 7.8 - 1.65 * k
        axis.add_patch(patches.FancyBboxPatch((0.1, y - 0.6), 6.4, 1.2, boxstyle="round,pad=0,rounding_size=0.25", fc="#f2f6fb", ec="#c9d6e6", lw=1, zorder=2))
        axis.text(3.3, y, name, ha="center", va="center", fontsize=8.8, color=INK)
        axis.plot([6.5, 8.5], [y, 4.5], color="#b9cbe2", lw=1.1, zorder=1)
    axis.add_patch(patches.Circle((8.6, 4.5), 0.42, fc=MAIN, ec="none", zorder=3))
    arrow(axis, (9.05, 4.5), (10.2, 4.5), INK)
    axis.add_patch(patches.Rectangle((10.4, 2.9), 5.5, 3.2, fc="white", ec=AXIS, lw=1.3, zorder=2))
    axis.scatter(12.2, 4.9, s=46, color=MAIN, zorder=4)
    axis.plot([12.2, 12.2], [2.9, 4.9], color=MAIN, lw=0.8, ls=(0, (2, 2)), zorder=3)
    axis.plot([10.4, 12.2], [4.9, 4.9], color=MAIN, lw=0.8, ls=(0, (2, 2)), zorder=3)
    axis.text(13.15, 2.6, "point on the screen", ha="center", va="top", fontsize=8.8, color=INK)

    # 5. the gaze while working
    axis = axes[2, 0]
    gaze = reading(rng)
    seen = gaze + [-1.3, -0.4] + rng.normal(0, 0.28, gaze.shape)
    panel(axis, 5, "Follow the gaze", "Each frame gives one gaze point. The time in\nthe left half is added up.")
    screen(axis, left_half=True)
    seen = np.clip(seen, 0.2, [WIDTH - 0.2, HEIGHT - 0.2])
    axis.scatter(*seen.T, s=13, color=MAIN, alpha=0.7, lw=0, zorder=3)
    axis.text(0.35, HEIGHT - 0.3, "left half", va="top", fontsize=8.8, color=SOFT)

    # 6. the comparison
    axis = axes[2, 1]
    panel(axis, 6, "Compare the shares", "The eye tracker measured the same minutes. The\ndifference is the webcam's error.")
    webcam, tracker = (100 * np.mean(g[:, 0] < WIDTH / 2) for g in (seen, gaze))
    long = 14.6 / 100
    for y, value, colour, name in ((5.9, webcam, MAIN, "Webcam"), (3.1, tracker, "#6b6b6b", "Eye tracker")):
        axis.add_patch(patches.Rectangle((0.2, y), 100 * long, 1.15, fc="#f0f0f0", ec="none", zorder=1))
        axis.add_patch(patches.Rectangle((0.2, y), value * long, 1.15, fc=colour, ec="none", zorder=2))
        axis.text(0.2, y + 1.38, f"{name}: {value:.0f}%", fontsize=8.8, color=INK)
    low, high = sorted((webcam, tracker))
    for v in (low, high):
        axis.plot([0.2 + v * long] * 2, [2.1, 3.1 if v == tracker else 5.9], color=WARM, lw=1, ls=(0, (2, 2)), zorder=3)
    arrow(axis, (0.2 + low * long, 2.1), (0.2 + high * long, 2.1), WARM, both=True)
    axis.text(0.2 + (low + high) / 2 * long, 1.75, f"error: {high - low:.0f} points", ha="center", va="top", fontsize=9.2, color=INK)
    _save(figure, path)


def two_errors(path: Path) -> None:
    """The same simulated gaze with the same size of error, once new at every point and once shared by all points."""
    rng = np.random.default_rng(8)
    sd = SHIFT_CM * WIDTH / SCREEN_CM
    gaze = reading(rng, 600)
    show = slice(0, 36)
    new, shared = rng.normal(0, sd, (4000, 600)), rng.normal(0, sd, (4000, 1))
    share = {"new": 100 * np.mean(gaze[:, 0] + new < WIDTH / 2, axis=1), "shared": 100 * np.mean(gaze[:, 0] + shared < WIDTH / 2, axis=1)}
    truth = 100 * np.mean(gaze[:, 0] < WIDTH / 2)
    moves = {"new": rng.normal(0, sd, gaze.shape), "shared": np.tile([-0.95, 0.5], (600, 1))}
    text = {
        "new": ("A   Every point has its own error", "The webcam misses to all sides. Some points\ncross the middle to the right, others to the\nleft, and over many points this evens out."),
        "shared": ("B   All points share one error", "The webcam misses to the same side all the\ntime. Here every point moves to the left, so\nthe left half gets too much of the time."),
    }
    figure = plt.figure(figsize=(7.4, 4.2))
    for column, kind in enumerate(("new", "shared")):
        title, note = text[kind]
        axis = figure.add_axes([0.01 + 0.51 * column, 0.44, 0.47, 0.44])
        panel(axis, None, "", "", y=(-0.1, HEIGHT + 0.1))
        axis.set_anchor("W")
        screen(axis, left_half=True)
        start, end = gaze[show], np.clip(gaze + moves[kind], 0.15, [WIDTH - 0.15, HEIGHT - 0.15])[show]
        axis.add_collection(LineCollection(np.stack([start, end], 1), color="#a9c8ee", lw=0.9, zorder=2))
        axis.scatter(*start.T, s=13, color="#6b6b6b", lw=0, zorder=3)
        axis.scatter(*end.T, s=16, color=MAIN, lw=0, zorder=4)
        axis.text(0, HEIGHT + 0.45, title, fontsize=10.5, color=INK, va="bottom")
        axis.text(0.3, 0.3, "left half", fontsize=8.8, color=SOFT)
        axis.text(WIDTH - 0.3, 0.3, "right half", fontsize=8.8, color=SOFT, ha="right")
        axis.text(0, -0.4, note, fontsize=8.8, color=SOFT, va="top", linespacing=1.35)
        axis = figure.add_axes([0.02 + 0.51 * column, 0.1, 0.44, 0.15])
        low, high = np.percentile(share[kind], [2.5, 97.5])
        axis.plot([0, 100], [0, 0], color=AXIS, lw=1, zorder=1)
        axis.plot([low, high], [0, 0], color=MAIN, lw=8, solid_capstyle="butt", zorder=2)
        axis.plot([truth, truth], [-0.5, 0.75], color=INK, lw=1.6, zorder=3)
        axis.text(truth, 0.9, f"true share {truth:.0f}%", ha="center", fontsize=8.8, color=INK)
        axis.text(low - 2, 0.32, f"webcam says {low:.0f} to {high:.0f}%", ha="right", fontsize=8.8, color=INK)
        axis.set_xlim(0, 100)
        axis.set_ylim(-0.7, 1.7)
        axis.set_yticks([])
        axis.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
        axis.tick_params(colors=SOFT, labelsize=8.8, length=0)
        axis.set_xlabel("Share of the time in the left half", fontsize=8.8, color=SOFT)
        for side in axis.spines.values():
            side.set_visible(False)
    legend = figure.add_axes([0.01, 0.96, 0.98, 0.05])
    legend.axis("off")
    legend.set_xlim(0, 100)
    legend.set_ylim(0, 1)
    for x, colour, name in ((0.8, "#6b6b6b", "where the person really looked"), (43, MAIN, "where the webcam puts it")):
        legend.scatter(x, 0.5, s=20, color=colour, lw=0)
        legend.text(x + 1.4, 0.5, name, fontsize=9.2, color=INK, va="center")
    print(f"true share {truth:.0f}%", {k: np.round(np.percentile(v, [2.5, 50, 97.5]), 1).tolist() for k, v in share.items()})
    _save(figure, path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("face", type=Path, help="canonical_face_model.obj")
    parser.add_argument("out", type=Path)
    options = parser.parse_args()
    steps(read_face(options.face), options.out / "method_steps.png")
    two_errors(options.out / "method_two_errors.png")
