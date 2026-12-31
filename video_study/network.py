"""A third kind of tracker: a neural network that reads the direction of gaze from a picture of the face.

    python -m video_study.network EOTT_FOLDER EYES_FOLDER WEIGHTS OUT_FOLDER P_01 P_02 ...

The network is UniGaze ViT-B/16, joint version (Qin et al., 2026), trained by its
authors on five public collections; the recordings used here are not among them.
WEIGHTS is the file unigaze_b16_joint.safetensors from huggingface.co/UniGaze,
for non-commercial use only and not part of this repository. This step needs
PyTorch. The landmarks come from EYES_FOLDER (video_study.eye_pixels).

Before the network sees it, each face is turned upright and brought to the same
distance, as the network's authors did for training (Zhang et al., 2018).
"""

from __future__ import annotations

import argparse
import json
import struct
import time
from pathlib import Path

import cv2
import numpy as np

from .dataset import EVERY, OTHER_TASKS_EVERY, read_log, task_of
from .eye_pixels import LANDMARK_SCALE

# Corners of the right eye, of the left eye (person's own sides) and of the nose, on the face
# model that comes with the ETH-XGaze data (mm; x right, y down, z away from the camera),
# and the MediaPipe landmarks at the same places.
FACE_MM = np.array([
    (-46.5095, -38.3271, 36.4160), (-17.7607, -32.5852, 29.0762), (18.0439, -30.9568, 29.0630), (44.7376, -34.1079, 36.7324),
    (-10.6117, 12.9583, 21.6228), (11.2896, 13.8642, 21.8379),
])
MEDIAPIPE = [33, 133, 362, 263, 240, 460]
FOCAL = 640.0  # the webcam's true focal length is unknown; the picture's width is the usual guess
SIZE, VIEW_FOCAL, VIEW_MM = 224, 960.0, 600.0
MEAN, SPREAD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)
BATCH = 64


def camera(width: int, height: int) -> np.ndarray:
    return np.array([[FOCAL * width / 640, 0, width / 2], [0, FOCAL * width / 640, height / 2], [0, 0, 1.0]])


def find_head(points: np.ndarray, cam: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Rotation of the head and the middle of the face in mm, from the six points in the picture."""
    points, none = points.astype(float).reshape(-1, 1, 2), np.zeros(4)
    _, turn, place = cv2.solvePnP(FACE_MM, points, cam, none, flags=cv2.SOLVEPNP_EPNP)
    _, turn, place = cv2.solvePnP(FACE_MM, points, cam, none, turn, place, True)
    rotation = cv2.Rodrigues(turn)[0]
    here = FACE_MM @ rotation.T + place.reshape(3)
    return rotation, (here[:4].mean(0) + here[4:].mean(0)) / 2


def upright_view(rotation: np.ndarray, middle: np.ndarray, cam: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The turn into a camera that looks straight at the face, and the matching change of the picture."""
    forward = middle / np.linalg.norm(middle)
    down = np.cross(forward, rotation[:, 0])
    down /= np.linalg.norm(down)
    turn = np.stack([np.cross(down, forward), down, forward])
    view = np.array([[VIEW_FOCAL, 0, SIZE / 2], [0, VIEW_FOCAL, SIZE / 2], [0, 0, 1.0]])
    nearer = np.diag([1.0, 1.0, VIEW_MM / np.linalg.norm(middle)])
    return turn, view @ nearer @ turn @ np.linalg.inv(cam)


def direction(pitch_yaw: np.ndarray, turn: np.ndarray) -> np.ndarray:
    """The network's two angles as a line of sight in the webcam's space, from the face outwards."""
    pitch, yaw = pitch_yaw[..., 0], pitch_yaw[..., 1]
    towards_face = np.stack([np.cos(pitch) * np.sin(yaw), np.sin(pitch), np.cos(pitch) * np.cos(yaw)], axis=-1)
    return -np.einsum("...ji,...j->...i", turn, towards_face)


def load_weights(path: Path) -> dict:
    """Read a safetensors file: a table of contents followed by plain numbers."""
    import torch

    data = Path(path).read_bytes()
    length = struct.unpack("<Q", data[:8])[0]
    contents = json.loads(data[8 : 8 + length])
    out = {}
    for name, entry in contents.items():
        if name == "__metadata__":
            continue
        if entry["dtype"] != "F32":
            raise ValueError(f"{name} is {entry['dtype']}, expected F32")
        start, stop = (8 + length + k for k in entry["data_offsets"])
        out[name] = torch.from_numpy(np.frombuffer(data[start:stop], np.float32).reshape(entry["shape"]).copy())
    return out


def build(weights: dict):
    """A vision transformer (Dosovitskiy et al., 2021) of the size the weights ask for, with two outputs."""
    import torch
    from torch import nn

    width, heads = weights["vit.cls_token"].shape[2], 12
    patch = weights["vit.patch_embed.proj.weight"].shape[-1]
    depth = 1 + max(int(k.split(".")[2]) for k in weights if k.startswith("vit.blocks."))
    if (width, patch, depth) != (768, 16, 12):
        raise ValueError("these are not the weights of the ViT-B/16 version")

    class Attention(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.qkv, self.proj = nn.Linear(width, 3 * width), nn.Linear(width, width)

        def forward(self, x):
            n, k, _ = x.shape
            q, key, v = self.qkv(x).reshape(n, k, 3, heads, width // heads).permute(2, 0, 3, 1, 4)
            return self.proj(nn.functional.scaled_dot_product_attention(q, key, v).transpose(1, 2).reshape(n, k, width))

    class Block(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.norm1, self.attn, self.norm2 = nn.LayerNorm(width, eps=1e-6), Attention(), nn.LayerNorm(width, eps=1e-6)
            self.mlp = nn.ModuleDict(dict(fc1=nn.Linear(width, 4 * width), fc2=nn.Linear(4 * width, width)))

        def forward(self, x):
            x = x + self.attn(self.norm1(x))
            return x + self.mlp["fc2"](nn.functional.gelu(self.mlp["fc1"](self.norm2(x))))

    class Transformer(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.cls_token = nn.Parameter(torch.zeros(1, 1, width))
            self.pos_embed = nn.Parameter(torch.zeros(1, 1 + (SIZE // patch) ** 2, width))
            self.patch_embed = nn.ModuleDict(dict(proj=nn.Conv2d(3, width, patch, patch)))
            self.blocks, self.norm = nn.ModuleList(Block() for _ in range(depth)), nn.LayerNorm(width, eps=1e-6)

        def forward(self, x):
            x = self.patch_embed["proj"](x).flatten(2).transpose(1, 2)
            x = torch.cat([self.cls_token.expand(len(x), -1, -1), x], 1) + self.pos_embed
            for block in self.blocks:
                x = block(x)
            return self.norm(x)[:, 0]

    class Gaze(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.vit, self.gaze_fc = Transformer(), nn.Linear(width, 2)

        def forward(self, x):
            return self.gaze_fc(self.vit(x))

    model = Gaze()
    model.load_state_dict({k: v for k, v in weights.items() if not k.startswith("vit.head.")})  # every name must fit
    return model.eval()


class Reader:
    """The network on the graphics card, or on the processor when there is none."""

    def __init__(self, weights: Path) -> None:
        import torch

        self.torch = torch
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = build(load_weights(weights)).to(self.device)
        self.mean, self.spread = (torch.tensor(v, device=self.device).view(1, 3, 1, 1) for v in (MEAN, SPREAD))

    def __call__(self, faces_bgr: np.ndarray) -> np.ndarray:
        """Pitch and yaw in radians for faces (n, 224, 224, 3)."""
        torch = self.torch
        with torch.inference_mode():
            x = torch.from_numpy(np.ascontiguousarray(faces_bgr[..., ::-1])).to(self.device).permute(0, 3, 1, 2).float() / 255
            return self.model((x - self.mean) / self.spread).float().cpu().numpy()


def frames_of(folder: Path):
    """The frames of video_study.dataset in the same order: time, number of the recording and picture."""
    starts = {int(e["sessionId"].split("_", 2)[1]): e["epoch"] / 1000 for e in read_log(folder) if e.get("type") == "recording start"}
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
                    yield starts[number] + stamp, number, picture
            index += 1
        video.release()


def extract(folder: Path, eyes: Path, reader: Reader, out: Path) -> str:
    d = np.load(eyes / f"{folder.name}.npz")
    times, points, n = d["times"], d["landmarks"][:, MEDIAPIPE] / LANDMARK_SCALE, len(d["times"])
    angles, turns, places = np.full((n, 2), np.nan, np.float32), np.full((n, 3, 3), np.nan), np.full((n, 3), np.nan)
    faces, rows, begun = np.empty((BATCH, SIZE, SIZE, 3), np.uint8), [], time.time()
    k = -1
    for k, (when, _, picture) in enumerate(frames_of(folder)):
        if when != times[k]:
            raise ValueError(f"{folder.name}: frame {k} is not the one the landmarks come from")
        if points[k].any():
            cam = camera(picture.shape[1], picture.shape[0])
            rotation, middle = find_head(points[k], cam)
            turns[k], change = upright_view(rotation, middle, cam)
            places[k] = middle / 10
            faces[len(rows)] = cv2.warpPerspective(picture, change, (SIZE, SIZE))
            rows.append(k)
        if len(rows) == BATCH:
            angles[rows], rows = reader(faces), []
    if rows:
        angles[rows] = reader(faces[: len(rows)])
    if k + 1 != n:
        raise ValueError(f"{folder.name}: {k + 1} frames in the videos, {n} in the file")
    partial = out / f"{folder.name}.part.npz"
    np.savez_compressed(
        partial, times=times, recording=d["recording"], pitch_yaw=angles,
        direction=direction(angles, turns).astype(np.float32), place_cm=places.astype(np.float32),
    )
    partial.replace(out / f"{folder.name}.npz")
    return f"{folder.name}: {n} frames, {np.isfinite(angles[:, 0]).mean():.1%} with a face, {n / (time.time() - begun):.0f} a second"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for name in ("folder", "eyes", "weights", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("people", nargs="+")
    o = parser.parse_args()
    o.out.mkdir(parents=True, exist_ok=True)
    todo = [n for n in o.people if (o.eyes / f"{n}.npz").exists() and not (o.out / f"{n}.npz").exists()]
    reader = Reader(o.weights) if todo else None
    for name in todo:
        print(extract(o.folder / name, o.eyes, reader, o.out), flush=True)


if __name__ == "__main__":
    main()
