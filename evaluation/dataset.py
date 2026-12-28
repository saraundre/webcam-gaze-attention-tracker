"""Read the MPIIFaceGaze zip and run the face model over it once.

    python -m evaluation.dataset MPIIFaceGaze.zip landmarks/

The pictures are read straight from the zip. One file per person is written with
the landmarks and head position of every picture, so later steps need seconds.
Nothing from the dataset is part of this repository.
"""

from __future__ import annotations

import argparse
import io
import zipfile
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from scipy.io import loadmat

from gaze.face import FaceReader, fetch_model

PEOPLE = tuple(f"p{i:02d}" for i in range(15))
ROOT = "MPIIFaceGaze"


@dataclass
class Labels:
    paths: list[str]  # "day01/0005.jpg", in recorded order
    target_px: np.ndarray  # (n, 2) point on the screen, pixels
    target_mm: np.ndarray  # (n, 3) the same point in camera space, millimetres
    face_mm: np.ndarray  # (n, 3) centre of the face in camera space
    screen_px: np.ndarray  # width, height
    screen_mm: np.ndarray

    @property
    def days(self) -> np.ndarray:
        return np.array([p.split("/")[0] for p in self.paths])


def read_labels(archive: zipfile.ZipFile, person: str) -> Labels:
    text = archive.read(f"{ROOT}/{person}/{person}.txt").decode()
    rows = [line.split() for line in text.splitlines() if line.strip()]
    numbers = np.array([[float(v) for v in row[1:27]] for row in rows])
    size = loadmat(io.BytesIO(archive.read(f"{ROOT}/{person}/Calibration/screenSize.mat")))
    px = np.array([size["width_pixel"].item(), size["height_pixel"].item()], dtype=float)
    mm = np.array([size["width_mm"].item(), size["height_mm"].item()], dtype=float)
    return Labels([r[0] for r in rows], numbers[:, 0:2], numbers[:, 23:26], numbers[:, 20:23], px, mm)


def geometry_residual(archive: zipfile.ZipFile, person: str, labels: Labels) -> float:
    """Largest distance in mm between the screen point carried into camera space
    and the 3D target given in the dataset. Zero means the columns are read right."""
    pose = loadmat(io.BytesIO(archive.read(f"{ROOT}/{person}/Calibration/monitorPose.mat")))
    rotation, _ = cv2.Rodrigues(pose["rvects"] if "rvects" in pose else pose["rvecs"])
    flat = np.c_[labels.target_px * labels.screen_mm / labels.screen_px, np.zeros(len(labels.paths))]
    placed = flat @ rotation.T + pose["tvecs"].ravel()
    return float(np.linalg.norm(placed - labels.target_mm, axis=1).max())


def extract(job: tuple[str, str, str]) -> str:
    source, target, person = job
    cv2.setNumThreads(1)
    with zipfile.ZipFile(source) as archive, FaceReader() as reader:
        labels = read_labels(archive, person)
        residual = geometry_residual(archive, person, labels)
        landmarks = np.full((len(labels.paths), 478, 2), np.nan, dtype=np.float32)
        heads = np.full((len(labels.paths), 4, 4), np.nan, dtype=np.float32)
        for i, path in enumerate(labels.paths):
            data = np.frombuffer(archive.read(f"{ROOT}/{person}/{path}"), np.uint8)
            face = reader.read(cv2.imdecode(data, cv2.IMREAD_COLOR))
            if face is not None:
                landmarks[i], heads[i] = face.landmarks, face.head
    np.savez(
        Path(target) / f"{person}.npz",
        landmarks=landmarks,
        heads=heads,
        paths=np.array(labels.paths),
        target_px=labels.target_px,
        target_mm=labels.target_mm,
        face_mm=labels.face_mm,
        screen_px=labels.screen_px,
        screen_mm=labels.screen_mm,
    )
    found = np.isfinite(heads[:, 0, 0]).sum()
    return f"{person}: face found in {found} of {len(labels.paths)} pictures, geometry residual {residual:.4f} mm"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("archive")
    parser.add_argument("out", type=Path)
    parser.add_argument("--workers", type=int, default=3)
    options = parser.parse_args()
    options.out.mkdir(parents=True, exist_ok=True)
    fetch_model()
    jobs = [(options.archive, str(options.out), p) for p in PEOPLE]
    with ProcessPoolExecutor(options.workers) as pool:
        for line in pool.map(extract, jobs):
            print(line, flush=True)


if __name__ == "__main__":
    main()
