"""Simulated faces and pictures for the tests. No real person is involved."""

from __future__ import annotations

import math

import numpy as np

from gaze.features import LEFT_EYE, RIGHT_EYE, FaceFrame


def head_matrix(yaw: float = 0.0, pitch: float = 0.0, roll: float = 0.0, position=(0.0, 0.0, -50.0)) -> np.ndarray:
    """Head matrix for angles in degrees, turned in the order yaw, pitch, roll."""
    y, p, r = (math.radians(v) for v in (yaw, pitch, roll))
    turn_y = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    turn_x = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    turn_z = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    matrix = np.eye(4)
    matrix[:3, :3] = turn_y @ turn_x @ turn_z
    matrix[:3, 3] = position
    return matrix


def face(iris_x=0.0, iris_y=0.0, lids=0.3, yaw=0.0, pitch=0.0, tilt=0.0, scale=60.0, centre=(640.0, 360.0)) -> FaceFrame:
    """A face whose irises sit at the given place, in units of the eye's width.

    `tilt` turns the whole face in the picture, in degrees.
    """
    points = np.zeros((478, 2))
    for eye, middle in ((RIGHT_EYE, -1.0), (LEFT_EYE, 1.0)):
        left_corner, right_corner = (eye["outer"], eye["inner"]) if middle < 0 else (eye["inner"], eye["outer"])
        points[left_corner] = (middle - 0.5, 0)
        points[right_corner] = (middle + 0.5, 0)
        points[eye["upper"]] = (middle, -lids / 2)
        points[eye["lower"]] = (middle, lids / 2)
        points[eye["iris"]] = (middle + iris_x, iris_y)
    a = math.radians(tilt)
    turned = points @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
    return FaceFrame(turned * scale + centre, head_matrix(yaw, pitch))


def looking_at(x: float, y: float) -> FaceFrame:
    """A simulated person looking at a screen point, half with the eyes, half with the head."""
    return face(iris_x=-0.12 * (x - 0.5), iris_y=0.06 * (y - 0.5), yaw=-14 * (x - 0.5), pitch=9 * (y - 0.5))
