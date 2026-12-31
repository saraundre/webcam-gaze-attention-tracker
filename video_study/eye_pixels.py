"""A second kind of tracker: the grey values of both eyes, the method of WebGazer (Papoutsaki et al., 2016).

    python -m video_study.eye_pixels EOTT_FOLDER OUT_FOLDER P_01 P_02 ...

WebGazer cuts out each eye, shrinks it to 10 by 6 pixels, turns it grey, evens
out the brightness and uses the 120 numbers in a ridge regression. This is an
independent version in Python, checked against the original in a browser
(tests/test_eye_pixels.py).

The step above goes through the videos once more, over exactly the frames of
video_study.dataset. It keeps the small grey eyes, the face landmarks and the
head position. These files show a person's face shape, so they stay out of the
repository.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np

from gaze.face import FaceReader

from .dataset import EVERY, OTHER_TASKS_EVERY, people, read_log, task_of

WIDTH, HEIGHT = 10, 6
SAMPLE_EVERY = 5  # WebGazer looks at every fifth pixel to learn how bright the eye is
LANDMARK_SCALE = 32  # landmarks are kept as whole numbers of 1/32 pixel

# The landmarks WebGazer takes for the upper and the lower lid. "Left" is the person's own left eye.
EYES = {
    "left": ((466, 388, 387, 386, 385, 384, 398), (263, 249, 390, 373, 374, 380, 381, 382, 362)),
    "right": ((246, 161, 160, 159, 158, 157, 173), (33, 7, 163, 144, 145, 153, 154, 155, 133)),
}


def eye_box(landmarks: np.ndarray, eye: str) -> tuple[int, int, int, int]:
    """Left, top, width and height of an eye: from the top left of the upper lid to the bottom right of the lower lid."""
    upper, lower = (landmarks[list(numbers)] for numbers in EYES[eye])
    left, top = np.floor(upper.min(0) + 0.5).astype(int)
    right, bottom = np.floor(lower.max(0) + 0.5).astype(int)
    return int(left), int(top), int(right - left), int(bottom - top)


def cut_out(picture: np.ndarray, box: tuple[int, int, int, int]) -> np.ndarray:
    """The box as a picture. Parts outside the picture are black, as on a browser's canvas."""
    left, top, width, height = box
    patch = np.zeros((height, width, 3), np.uint8)
    y0, y1 = max(top, 0), min(top + height, picture.shape[0])
    x0, x1 = max(left, 0), min(left + width, picture.shape[1])
    if y1 > y0 and x1 > x0:
        patch[y0 - top : y1 - top, x0 - left : x1 - left] = picture[y0:y1, x0:x1]
    return patch


def small_grey(patch_bgr: np.ndarray) -> np.ndarray:
    """An eye as 6 rows of 10 grey values."""
    small = cv2.resize(patch_bgr, (WIDTH, HEIGHT), interpolation=cv2.INTER_AREA).astype(float)
    return np.rint(small @ (0.114, 0.587, 0.299)).astype(np.uint8)


def even_out(grey: np.ndarray) -> np.ndarray:
    """Histogram equalisation of flat grey pictures (n, 60): each value becomes the share of sampled pixels up to it, times 255."""
    grey = np.atleast_2d(grey).astype(int)
    sample = np.sort(grey[:, ::SAMPLE_EVERY], axis=1)
    up_to = (sample[:, None, :] <= grey[:, :, None]).sum(2)
    return up_to * (255 * SAMPLE_EVERY / grey.shape[1])


def eye_features(grey: np.ndarray) -> np.ndarray:
    """The 120 numbers of WebGazer from grey eyes (n, 2, 6, 10): the left eye, then the right."""
    n = len(grey)
    return np.hstack([even_out(grey[:, eye].reshape(n, -1)) for eye in (0, 1)])


def extract(folder: Path, out: Path) -> str:
    log = read_log(folder)
    starts = {int(e["sessionId"].split("_", 2)[1]): e["epoch"] / 1000 for e in log if e.get("type") == "recording start"}
    times, recording, grey, landmarks, head = [], [], [], [], []
    with FaceReader() as reader:
        for path in sorted(folder.glob("*.webm")):
            found = task_of(path.name)
            if not found or found[0] not in starts:
                continue
            number, task = found
            every, index, video = EVERY.get(task, OTHER_TASKS_EVERY), 0, cv2.VideoCapture(str(path))
            while video.grab():
                if index % every == 0:
                    stamp = video.get(cv2.CAP_PROP_POS_MSEC) / 1000
                    ok, picture = video.retrieve()
                    if ok:
                        face = reader.read(picture)
                        eyes, points, matrix = np.zeros((2, HEIGHT, WIDTH), np.uint8), np.zeros((478, 2), np.int16), np.zeros((4, 4), np.float32)
                        if face:
                            points = np.rint(face.landmarks * LANDMARK_SCALE).clip(-32768, 32767).astype(np.int16)
                            matrix = face.head.astype(np.float32)
                            for k, eye in enumerate(EYES):
                                box = eye_box(face.landmarks, eye)
                                if box[2] > 0 and box[3] > 0:
                                    eyes[k] = small_grey(cut_out(picture, box))
                        times.append(starts[number] + stamp)
                        recording.append(number)
                        grey.append(eyes)
                        landmarks.append(points)
                        head.append(matrix)
                index += 1
            video.release()
    partial = out / f"{folder.name}.part.npz"
    np.savez_compressed(
        partial, times=np.array(times), recording=np.array(recording), grey=np.array(grey),
        landmarks=np.array(landmarks), head=np.array(head),
    )
    partial.replace(out / f"{folder.name}.npz")
    return f"{folder.name}: {len(times)} frames, face found in {np.mean([m[3, 3] != 0 for m in head]):.1%}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("people", nargs="+")
    options = parser.parse_args()
    options.out.mkdir(parents=True, exist_ok=True)
    cv2.setNumThreads(1)
    known = people(options.folder)
    for name in options.people:
        if name in known and not (options.out / f"{name}.npz").exists():
            print(extract(options.folder / name, options.out), flush=True)


if __name__ == "__main__":
    main()
