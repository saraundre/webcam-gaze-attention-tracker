"""Screen size and the full-screen calibration dots."""

from __future__ import annotations

import sys

import cv2
import numpy as np

WINDOW = "calibration"


def screen_size() -> tuple[int, int]:
    """Width and height of the main screen in real pixels.

    Windows reports a smaller size to programs that have not said they handle
    display scaling, which would put every dot in the wrong place.
    """
    if sys.platform == "win32":
        import ctypes

        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except (AttributeError, OSError):
            ctypes.windll.user32.SetProcessDPIAware()
        return ctypes.windll.user32.GetSystemMetrics(0), ctypes.windll.user32.GetSystemMetrics(1)
    import tkinter

    root = tkinter.Tk()
    root.withdraw()
    size = root.winfo_screenwidth(), root.winfo_screenheight()
    root.destroy()
    return size


def dot_positions(rows: int, columns: int, edge: float = 0.06) -> list[tuple[float, float]]:
    """Evenly spread dots as fractions of the screen, in an order that jumps around.

    Reading order would let the eyes run ahead to the next dot.
    """
    xs = np.linspace(edge, 1 - edge, columns)
    ys = np.linspace(edge, 1 - edge, rows)
    dots = [(float(x), float(y)) for y in ys for x in xs]
    order = np.random.default_rng(0).permutation(len(dots))
    return [dots[i] for i in order]


def open_window() -> None:
    cv2.namedWindow(WINDOW, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(WINDOW, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)


def draw_dot(size: tuple[int, int], dot: tuple[float, float], progress: float) -> np.ndarray:
    """A dark screen with one dot; the ring closes in as the time runs out."""
    width, height = size
    canvas = np.full((height, width, 3), 32, dtype=np.uint8)
    centre = (int(round(dot[0] * (width - 1))), int(round(dot[1] * (height - 1))))
    radius = int(8 + 28 * (1 - min(1.0, max(0.0, progress))))
    cv2.circle(canvas, centre, radius, (200, 200, 200), 2, cv2.LINE_AA)
    cv2.circle(canvas, centre, 6, (255, 255, 255), -1, cv2.LINE_AA)
    return canvas


def show(canvas: np.ndarray) -> bool:
    """Show a picture; False when Esc is pressed."""
    cv2.imshow(WINDOW, canvas)
    return cv2.waitKey(1) & 0xFF != 27


def close_window() -> None:
    cv2.destroyWindow(WINDOW)
