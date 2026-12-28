"""Learn one person's link between eye features and points on the screen.

The link is a ridge regression: a weighted sum of the features, with the weights
held small so that a handful of calibration points cannot bend it too far.
Screen points are fractions of the screen, (0, 0) top left and (1, 1) bottom
right.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

from .features import FEATURE_SETS

# How much each feature typically moves while one person looks around a screen.
# Dividing by a fixed size, and not by the spread seen in the calibration, keeps
# a feature that hardly moved during calibration from getting a large weight.
TYPICAL_SPREAD = {
    "iris_x": 0.05,
    "iris_y": 0.03,
    "lid_opening": 0.05,
    "yaw": 5.0,
    "pitch": 5.0,
    "roll": 5.0,
    "head_x": 3.0,
    "head_y": 3.0,
    "head_z": 5.0,
}

DEFAULT_FEATURES = "iris+head"
DEFAULT_RIDGE = 1.0


@dataclass
class Calibration:
    feature_set: str
    ridge: float
    feature_mean: list[float]
    weights: list[list[float]]  # one row per feature, columns x and y
    screen_mean: list[float]
    points: int

    def predict(self, features: np.ndarray) -> np.ndarray:
        """Screen points for features of shape (n, k) or (k,). Not cut to the screen."""
        x = (np.asarray(features, dtype=float) - self.feature_mean) / _spread(self.feature_set)
        return x @ np.array(self.weights) + self.screen_mean

    def save(self, path: Path) -> None:
        Path(path).write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "Calibration":
        return cls(**json.loads(Path(path).read_text(encoding="utf-8")))


def _spread(feature_set: str) -> np.ndarray:
    return np.array([TYPICAL_SPREAD[name] for name in FEATURE_SETS[feature_set]])


def fit(
    features: np.ndarray,
    screen: np.ndarray,
    feature_set: str = DEFAULT_FEATURES,
    ridge: float = DEFAULT_RIDGE,
) -> Calibration:
    """Fit on one row per calibration point: features (n, k), screen points (n, 2)."""
    features, screen = np.asarray(features, dtype=float), np.asarray(screen, dtype=float)
    if len(features) != len(screen):
        raise ValueError("features and screen points differ in number")
    if len(features) < 3:
        raise ValueError("calibration needs at least 3 points")
    if not np.isfinite(features).all():
        raise ValueError("calibration features contain missing values")
    feature_mean, screen_mean = features.mean(0), screen.mean(0)
    x = (features - feature_mean) / _spread(feature_set)
    weights = np.linalg.solve(x.T @ x + ridge * np.eye(x.shape[1]), x.T @ (screen - screen_mean))
    return Calibration(
        feature_set, float(ridge), feature_mean.tolist(), weights.tolist(), screen_mean.tolist(), len(x)
    )
