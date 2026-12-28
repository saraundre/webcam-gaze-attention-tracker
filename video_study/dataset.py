"""Read the Eye of the Typer dataset and run the face model over its webcam videos once.

    python -m video_study.dataset EOTT_FOLDER OUT_FOLDER P_01 P_02 ...

One file per person is written with the five numbers per frame, the eye
tracker's gaze, the clicks and the positions of the dots. No picture is kept.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

import cv2
import numpy as np

from gaze.face import FaceReader
from gaze.features import FEATURE_SETS, describe

FEATURES = FEATURE_SETS["everything"]
QUERIES = (
    "benefits_of_running",
    "educational_advantages_of_social_networking_sites",
    "where_to_find_morel_mushrooms",
    "tooth_abscess",
)
TASKS = ("dot_test", "dot_test_final", *QUERIES, *(f"{q}_writing" for q in QUERIES))
EVERY = {"dot_test": 1, "dot_test_final": 1}  # read every frame of the dots, every third of the rest
OTHER_TASKS_EVERY = 3


def people(folder: Path) -> dict[str, dict]:
    with open(Path(folder) / "participant_characteristics.csv", encoding="utf-8-sig") as handle:
        return {row["Participant ID"].strip(): row for row in csv.DictReader(handle)}


def task_of(name: str) -> tuple[int, str] | None:
    """(number of the recording, task) from a video's file name."""
    found = re.fullmatch(r"\d+_(\d+)_-study-(\w+)\.webm", name)
    return (int(found[1]), found[2]) if found and found[2] in TASKS else None


def read_log(folder: Path) -> list[dict]:
    (path,) = Path(folder).glob("[0-9]*.json")
    return json.loads(path.read_text(encoding="utf-8"))


def read_tobii(folder: Path) -> np.ndarray:
    """Rows of seconds, x, y: the mean of the valid eyes, as fractions of the screen."""
    rows = []
    with open(Path(folder) / f"{Path(folder).name}.txt", encoding="utf-8") as handle:
        for line in handle:
            try:
                sample = json.loads(line)
            except json.JSONDecodeError:
                continue  # a few files end in the middle of a line
            points = [
                sample[f"{eye}_gaze_point_on_display_area"]
                for eye in ("left", "right")
                if sample[f"{eye}_gaze_point_validity"] == 1
            ]
            x, y = np.mean(points, axis=0) if points else (np.nan, np.nan)
            rows.append((sample["true_time"], x, y))
    return np.array(rows)


def read_video(path: Path, start: float, every: int, reader: FaceReader) -> tuple[np.ndarray, np.ndarray]:
    """Time and features of the frames. The time is the frame's own time stamp in the file."""
    video = cv2.VideoCapture(str(path))
    times, features, index = [], [], 0
    while video.grab():
        if index % every == 0:
            stamp = video.get(cv2.CAP_PROP_POS_MSEC) / 1000
            ok, picture = video.retrieve()
            if ok:
                face = reader.read(picture)
                found = describe(face) if face else {}
                times.append(start + stamp)
                features.append([found.get(name, np.nan) for name in FEATURES])
        index += 1
    video.release()
    return np.array(times), np.array(features, dtype=np.float32).reshape(-1, len(FEATURES))


def extract(folder: Path, out: Path, info: dict) -> str:
    name = folder.name
    log = read_log(folder)
    starts = {}
    for entry in log:
        if entry.get("type") == "recording start":
            number, page = entry["sessionId"].split("_", 2)[1:]
            starts[int(number)] = entry["epoch"] / 1000
    screen = np.array([float(info["Display Width (pixels)"]), float(info["Display Height (pixels)"])])
    clicks = np.array(
        [
            (e["epoch"] / 1000, e["clientX"], e["clientY"], e["screenX"], e["screenY"], e["windowInnerWidth"], e["windowInnerHeight"])
            for e in log
            if e.get("type") == "mouseclick" and e["webpage"].endswith("/dot_test.htm")
        ],
        dtype=float,
    ).reshape(-1, 7)
    offsets = np.array([(e["screenX"] - e["clientX"], e["screenY"] - e["clientY"]) for e in log if e.get("type") == "mousemove"])
    recordings, all_times, all_features, numbers = [], [], [], []
    with FaceReader() as reader:
        for path in sorted(folder.glob("*.webm")):
            found = task_of(path.name)
            if not found or found[0] not in starts:
                continue
            number, task = found
            times, features = read_video(path, starts[number], EVERY.get(task, OTHER_TASKS_EVERY), reader)
            recordings.append((number, task, len(times)))
            all_times.append(times)
            all_features.append(features)
            numbers.append(np.full(len(times), number))
    dots = []
    final = folder / "final_dot_test_locations.tsv"
    if final.exists():
        with open(final, encoding="utf-8") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                dots.append((float(row["Epoch"]) / 1000, float(row["Dot_X"]), float(row["Dot_Y"])))
    np.savez_compressed(
        out / f"{name}.npz",
        times=np.concatenate(all_times),
        features=np.concatenate(all_features),
        recording=np.concatenate(numbers),
        recordings=np.array([(str(a), b, str(c)) for a, b, c in recordings]),
        tobii=read_tobii(folder),
        clicks=clicks,
        final_dots=np.array(dots, dtype=float).reshape(-1, 3),
        page_offset=np.median(offsets, axis=0),
        screen_px=screen,
        screen_cm=np.array([float(info["Screen Width (cm)"]), float(info["Screen Height (cm)"])]),
        distance_cm=float(info["Distance From Screen (cm)"] or "nan"),
        setting=info["Setting"].strip(),
    )
    total = sum(len(t) for t in all_times)
    face = np.isfinite(np.concatenate(all_features)[:, 0]).mean()
    return f"{name}: {len(recordings)} recordings, {total} frames, face found in {face:.1%}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("people", nargs="+")
    options = parser.parse_args()
    options.out.mkdir(parents=True, exist_ok=True)
    table = people(options.folder)
    cv2.setNumThreads(1)
    for name in options.people:
        if not (options.out / f"{name}.npz").exists():
            print(extract(options.folder / name, options.out, table[name]), flush=True)


if __name__ == "__main__":
    main()
