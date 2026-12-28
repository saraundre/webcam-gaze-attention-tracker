"""Draw where the gaze rested."""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from .dwell import OFF_SCREEN, Zones, frame_durations


def dwell_density(rows, width: int = 320, height: int = 200, blur: float = 0.06) -> np.ndarray:
    """Seconds of gaze over the screen, blurred by `blur` of the screen width.

    The blur is there because one estimate is only good to a few centimetres; a
    sharper picture would show detail that was not measured.
    """
    grid = np.zeros((height, width), dtype=np.float64)
    for row, seconds in zip(rows, frame_durations([r.seconds for r in rows])):
        if row.x is None or row.state == OFF_SCREEN:
            continue
        column = min(width - 1, max(0, int(row.x * width)))
        line = min(height - 1, max(0, int(row.y * height)))
        grid[line, column] += seconds
    return cv2.GaussianBlur(grid, (0, 0), blur * width, borderType=cv2.BORDER_REFLECT)


def attention_map(rows, zones: Zones, summary: dict, path: Path, title: str = "Gaze on screen") -> None:
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    blues = LinearSegmentedColormap.from_list("blues", ["#ffffff", "#cce3fd", "#84b9f3", "#519ced"])
    figure, axis = plt.subplots(figsize=(8, 5), dpi=150)
    axis.imshow(dwell_density(rows), cmap=blues, extent=(0, 1, 1, 0), aspect="auto")
    for c in range(1, zones.columns):
        axis.axvline(c / zones.columns, color="#c2c2c2", lw=1)
    for r in range(1, zones.rows):
        axis.axhline(r / zones.rows, color="#c2c2c2", lw=1)
    for r in range(zones.rows):
        for c in range(zones.columns):
            zone = summary["zones"][f"r{r + 1}c{c + 1}"]
            share = zone["share_of_on_screen"]
            text = f"{zone['seconds']:.1f} s" + ("" if share is None else f"\n{share:.0%}")
            axis.text(
                (c + 0.5) / zones.columns, (r + 0.5) / zones.rows, text,
                ha="center", va="center", fontsize=12, color="#191919",
            )
    axis.set(xticks=[], yticks=[])
    for side in axis.spines.values():
        side.set_color("#c2c2c2")
    axis.set_title(
        f"{title}: {summary['seconds_on_screen']:.1f} s of {summary['seconds_total']:.1f} s",
        loc="left", fontsize=12, color="#191919",
    )
    figure.savefig(path, bbox_inches="tight", facecolor="#ffffff")
    plt.close(figure)
