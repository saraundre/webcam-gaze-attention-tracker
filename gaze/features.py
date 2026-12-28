"""Turn face landmarks into the few numbers that say where the eyes point.

Every distance is measured in pixels before it is turned into a ratio. MediaPipe
returns x and y as fractions of the image width and height, and those two
fractions are not the same length unless the image is square.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

# Landmark numbers of the MediaPipe face mesh. "Right" and "left" are the
# person's own, so the right eye is on the left side of an unmirrored picture.
RIGHT_EYE = {"outer": 33, "inner": 133, "upper": 159, "lower": 145, "iris": 468}
LEFT_EYE = {"outer": 263, "inner": 362, "upper": 386, "lower": 374, "iris": 473}

IRIS_NAMES = ("iris_x", "iris_y", "lid_opening")
HEAD_NAMES = ("yaw", "pitch")
OTHER_HEAD_NAMES = ("roll", "head_x", "head_y", "head_z")

# The program uses "iris+head". The others are there to be compared with it.
FEATURE_SETS = {
    "iris": IRIS_NAMES,
    "head": HEAD_NAMES,
    "head+place": HEAD_NAMES + OTHER_HEAD_NAMES,
    "iris+head": IRIS_NAMES + HEAD_NAMES,
    "everything": IRIS_NAMES + HEAD_NAMES + OTHER_HEAD_NAMES,
}

# An eye counts as closed when the gap between the lids is under this share of
# the eye's width. Frames with closed eyes are left out of the gaze estimate.
CLOSED_EYE = 0.15


@dataclass(frozen=True)
class FaceFrame:
    """What the face model found in one picture."""

    landmarks: np.ndarray  # (478, 2), pixels
    head: np.ndarray  # (4, 4), head position and rotation, centimetres


def _eye(landmarks: np.ndarray, eye: dict[str, int]) -> tuple[float, float, float]:
    """Iris position and lid opening of one eye, in units of the eye's width.

    The eye's own axis runs between its two corners, from the left of the
    picture to the right, so tilting the head does not move the iris position.
    """
    a, b = landmarks[eye["outer"]], landmarks[eye["inner"]]
    if a[0] > b[0]:
        a, b = b, a
    width = float(np.hypot(*(b - a)))
    if width == 0:
        return math.nan, math.nan, math.nan
    along = (b - a) / width
    down = np.array([-along[1], along[0]])
    offset = landmarks[eye["iris"]] - (a + b) / 2
    lids = landmarks[eye["lower"]] - landmarks[eye["upper"]]
    return (
        float(offset @ along) / width,
        float(offset @ down) / width,
        float(lids @ down) / width,
    )


def head_angles(matrix: np.ndarray) -> tuple[float, float, float]:
    """Yaw, pitch and roll in degrees from a 4 by 4 head matrix."""
    r = np.asarray(matrix, dtype=float)[:3, :3]
    r = r / np.linalg.norm(r, axis=0)
    yaw = math.degrees(math.atan2(r[0, 2], r[2, 2]))
    pitch = math.degrees(math.asin(max(-1.0, min(1.0, -r[1, 2]))))
    roll = math.degrees(math.atan2(r[1, 0], r[1, 1]))
    return yaw, pitch, roll


def describe(face: FaceFrame) -> dict[str, float]:
    """All features of one picture, by name."""
    right = _eye(face.landmarks, RIGHT_EYE)
    left = _eye(face.landmarks, LEFT_EYE)
    iris = [(r + l) / 2 for r, l in zip(right, left)]
    values = dict(zip(IRIS_NAMES, iris))
    values.update(zip(HEAD_NAMES + OTHER_HEAD_NAMES, (*head_angles(face.head), *face.head[:3, 3].tolist())))
    return values


def eyes_closed(features: dict[str, float]) -> bool:
    return not features["lid_opening"] >= CLOSED_EYE


def vector(features: dict[str, float], feature_set: str = "iris+head") -> np.ndarray:
    return np.array([features[name] for name in FEATURE_SETS[feature_set]], dtype=float)
