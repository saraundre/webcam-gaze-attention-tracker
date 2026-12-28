"""Command line: calibrate, then track.

    python -m gaze calibrate
    python -m gaze track --seconds 60
"""

from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime
from pathlib import Path

from .calibration import Calibration
from .dwell import EYES_CLOSED, NO_FACE, OFF_SCREEN, Zones
from .face import FaceReader
from .tracker import Row, calibrate, camera_frames, save_session, track


def _grid(text: str) -> tuple[int, int]:
    try:
        rows, columns = (int(part) for part in text.lower().split("x"))
    except ValueError:
        raise argparse.ArgumentTypeError("write rows x columns, for example 2x2") from None
    if not (1 <= rows <= 10 and 1 <= columns <= 10):
        raise argparse.ArgumentTypeError("rows and columns must be between 1 and 10")
    return rows, columns


def _dots(text: str) -> tuple[int, int]:
    rows, columns = _grid(text)
    if rows < 2 or columns < 2:
        raise argparse.ArgumentTypeError("calibration needs at least 2 rows and 2 columns of dots")
    return rows, columns


def _seconds(text: str) -> float:
    try:
        value = float(text)
    except ValueError:
        value = 0.0
    if not value > 0:
        raise argparse.ArgumentTypeError("write a number of seconds above 0")
    return value


def _source(text: str) -> int | str:
    return int(text) if text.isdigit() else text


def run_calibration(options) -> int:
    from . import screen

    options.calibration.parent.mkdir(parents=True, exist_ok=True)
    size = screen.screen_size()
    dots = screen.dot_positions(*options.dots)
    with FaceReader() as reader:
        print(f"Look at each of the {len(dots)} dots until it moves. Press Esc to stop.")
        screen.open_window()
        try:
            result, missed = calibrate(
                dots,
                camera_frames(options.source),
                reader.read,
                lambda dot, progress: screen.show(screen.draw_dot(size, dot, progress)),
            )
        finally:
            screen.close_window()
    result.save(options.calibration)
    print(f"Saved {options.calibration} from {result.points} dots" + (f"; {len(missed)} dots had no open eyes" if missed else ""))
    return 0


def run_tracking(options) -> int:
    if not options.calibration.exists():
        print(f"{options.calibration} not found. Run `python -m gaze calibrate` first.", file=sys.stderr)
        return 2
    zones = Zones(*options.zones)
    calibration = Calibration.load(options.calibration)
    folder = options.out or Path("sessions") / datetime.now().strftime("%Y-%m-%d_%H%M%S")
    folder.mkdir(parents=True, exist_ok=True)
    rows: list[Row] = []
    finished = options.seconds is None and isinstance(options.source, str)  # a video file simply ends
    problem = None
    with FaceReader() as reader:
        print("Tracking. Press Ctrl+C to stop.")
        printed = time.monotonic()
        try:
            for row in track(camera_frames(options.source), reader.read, calibration, zones):
                rows.append(row)
                if time.monotonic() - printed > 1:
                    printed = time.monotonic()
                    print(f"\r{row.seconds:6.1f} s  {row.state:<12}", end="", flush=True)
                if options.seconds and row.seconds >= options.seconds:
                    finished = True
                    break
        except KeyboardInterrupt:
            finished = True
        except Exception as error:  # keep what was recorded so far
            problem = error
    print()
    if not rows:
        print(problem or "No frames were read.", file=sys.stderr)
        return 1
    summary = save_session(rows, zones, folder)
    for name, zone in summary["zones"].items():
        share = zone["share_of_on_screen"]
        print(f"{name}  {zone['seconds']:6.1f} s  " + ("" if share is None else f"{share:.0%}"))
    for name in (OFF_SCREEN, EYES_CLOSED, NO_FACE):
        print(f"{name:<12}{summary[f'seconds_{name}']:6.1f} s")
    print(f"Saved in {folder}")
    if problem or not finished:
        reason = problem or "the camera or video ended early"
        print(f"Warning: recording stopped after {rows[-1].seconds:.1f} s: {reason}", file=sys.stderr)
        return 1
    return 0


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m gaze", description="Webcam gaze and dwell time.")
    commands = parser.add_subparsers(dest="command", required=True)
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument("--source", type=_source, default=0, help="camera number or video file (default: 0)")
    shared.add_argument("--calibration", type=Path, default=Path("calibration.json"))

    c = commands.add_parser("calibrate", parents=[shared], help="look at dots so the program learns your eyes")
    c.add_argument("--dots", type=_dots, default=(4, 4), help="rows x columns of dots (default: 4x4)")
    c.set_defaults(run=run_calibration)

    t = commands.add_parser("track", parents=[shared], help="record gaze and dwell time")
    t.add_argument("--zones", type=_grid, default=(2, 2), help="rows x columns of screen zones (default: 2x2)")
    t.add_argument("--seconds", type=_seconds, help="stop after this many seconds")
    t.add_argument("--out", type=Path, help="folder for the results (default: sessions/<date and time>)")
    t.set_defaults(run=run_tracking)

    options = parser.parse_args(arguments)
    try:
        return options.run(options)
    except KeyboardInterrupt:
        print("Stopped.", file=sys.stderr)
        return 130
    except (RuntimeError, OSError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
