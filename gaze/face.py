"""The face model: download, check and run it."""

from __future__ import annotations

import hashlib
import urllib.request
from pathlib import Path

import cv2
import numpy as np

from .features import FaceFrame

MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/face_landmarker/"
    "face_landmarker/float16/1/face_landmarker.task"
)
MODEL_SHA256 = "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff"
MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "face_landmarker.task"


def fetch_model(path: Path = MODEL_PATH) -> Path:
    """Return the model file, downloading it once and checking its fingerprint."""
    path = Path(path)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        partial = path.with_suffix(".part")
        urllib.request.urlretrieve(MODEL_URL, partial)
        partial.replace(path)
    found = hashlib.sha256(path.read_bytes()).hexdigest()
    if found != MODEL_SHA256:
        raise RuntimeError(f"{path} is not the expected model file (sha256 {found}). Delete it and run again.")
    return path


class FaceReader:
    """Find one face in a picture. With `video=True` it follows the face between frames."""

    def __init__(self, model: Path = MODEL_PATH, video: bool = False):
        import mediapipe as mp
        from mediapipe.tasks.python import BaseOptions, vision

        self._mp = mp
        self._video = video
        self._last_ms = -1
        self._model = vision.FaceLandmarker.create_from_options(
            vision.FaceLandmarkerOptions(
                base_options=BaseOptions(model_asset_buffer=Path(fetch_model(model)).read_bytes()),
                running_mode=vision.RunningMode.VIDEO if video else vision.RunningMode.IMAGE,
                num_faces=1,
                output_facial_transformation_matrixes=True,
            )
        )

    def read(self, picture_bgr: np.ndarray, seconds: float = 0.0) -> FaceFrame | None:
        """Landmarks and head position, or None when no face is found."""
        height, width = picture_bgr.shape[:2]
        image = self._mp.Image(
            image_format=self._mp.ImageFormat.SRGB,
            data=cv2.cvtColor(picture_bgr, cv2.COLOR_BGR2RGB),
        )
        if self._video:
            # The model refuses a time stamp that does not move forward.
            self._last_ms = max(self._last_ms + 1, int(round(seconds * 1000)))
            result = self._model.detect_for_video(image, self._last_ms)
        else:
            result = self._model.detect(image)
        if not result.face_landmarks:
            return None
        points = np.array([(p.x * width, p.y * height) for p in result.face_landmarks[0]])
        return FaceFrame(points, np.array(result.facial_transformation_matrixes[0], dtype=float))

    def close(self) -> None:
        self._model.close()

    def __enter__(self) -> "FaceReader":
        return self

    def __exit__(self, *_) -> None:
        self.close()
