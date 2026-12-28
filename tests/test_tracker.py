"""The whole path on a simulated person: calibrate on dots, then follow a known gaze."""

import itertools
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from gaze.dwell import Zones
from gaze.screen import dot_positions, draw_dot
from gaze.tracker import calibrate, save_session, track
from tests.helpers import face, looking_at


class Person:
    """Looks at whatever `where` says. Frames carry the time only; `read` returns the face."""

    def __init__(self, rate=30):
        self.where = (0.5, 0.5)
        self.rate = rate

    def frames(self):
        i = 0
        while True:
            yield i / self.rate, np.zeros((1, 1, 3), np.uint8)
            i += 1

    def read(self, picture):
        if self.where == "gone":
            return None
        if self.where == "closed":
            return face(lids=0.02)
        return looking_at(*self.where)

    def follow(self, dot, progress):
        self.where = dot
        return True


class WholePath(unittest.TestCase):
    def calibrated(self, person):
        return calibrate(dot_positions(4, 4), person.frames(), person.read, person.follow)

    def test_calibrates_on_every_dot(self):
        model, missed = self.calibrated(Person())
        self.assertEqual((model.points, missed), (16, []))

    def test_dwell_time_of_a_known_gaze(self):
        person = Person()
        model, _ = self.calibrated(person)
        script = [((0.2, 0.2), 3.0), ((0.8, 0.8), 1.0), ("closed", 0.5), ("gone", 0.5), ((0.2, 0.8), 1.0), ((2.0, 0.5), 1.0)]

        def frames():
            i = 0
            for where, seconds in script:
                for _ in range(round(seconds * 30)):
                    person.where = where
                    yield i / 30, np.zeros((1, 1, 3), np.uint8)
                    i += 1

        rows = list(track(frames(), person.read, model, Zones(2, 2)))
        with tempfile.TemporaryDirectory() as folder:
            summary = save_session(rows, Zones(2, 2), Path(folder))
            self.assertEqual(json.loads((Path(folder) / "summary.json").read_text()), summary)
            self.assertEqual(len((Path(folder) / "gaze.csv").read_text().splitlines()), len(rows) + 1)
            self.assertGreater((Path(folder) / "attention.png").stat().st_size, 1000)
        # The running median moves on two or three frames after the eyes do.
        self.assertAlmostEqual(summary["zones"]["r1c1"]["seconds"], 3.0, delta=0.11)
        self.assertAlmostEqual(summary["zones"]["r2c2"]["seconds"], 1.0, delta=0.11)
        self.assertAlmostEqual(summary["zones"]["r2c1"]["seconds"], 1.0, delta=0.11)
        self.assertAlmostEqual(summary["seconds_off_screen"], 1.0, delta=0.11)
        self.assertAlmostEqual(summary["seconds_eyes_closed"], 0.5, delta=0.01)
        self.assertAlmostEqual(summary["seconds_no_face"], 0.5, delta=0.01)

    def test_no_face_stops_the_calibration(self):
        person = Person()
        person.follow = lambda dot, progress: setattr(person, "where", "gone") or True
        with self.assertRaises(RuntimeError):
            self.calibrated(person)

    def test_camera_that_stops_gives_no_calibration(self):
        person = Person()
        short = itertools.islice(person.frames(), 500)  # enough for 9 of the 16 dots
        with self.assertRaisesRegex(RuntimeError, "camera stopped"):
            calibrate(dot_positions(4, 4), short, person.read, person.follow)

    def test_a_blink_does_not_carry_the_old_place_over(self):
        person = Person()
        model, _ = self.calibrated(person)
        script = [(0.2, 0.2)] * 30 + ["closed"] * 10 + [(0.8, 0.8)] * 30

        def frames():
            for i, where in enumerate(script):
                person.where = where
                yield i / 30, np.zeros((1, 1, 3), np.uint8)

        states = [r.state for r in track(frames(), person.read, model, Zones(2, 2))]
        self.assertEqual(states, ["r1c1"] * 30 + ["eyes_closed"] * 10 + ["r2c2"] * 30)

    def test_esc_stops_the_calibration(self):
        person = Person()
        person.follow = lambda dot, progress: False
        with self.assertRaises(KeyboardInterrupt):
            self.calibrated(person)

    def test_dot_is_drawn_where_it_should_be(self):
        canvas = draw_dot((1920, 1080), (0.94, 0.06), 1.0)
        rows, columns = np.where(canvas[:, :, 0] == 255)
        self.assertAlmostEqual(columns.mean(), 0.94 * 1919, delta=1)
        self.assertAlmostEqual(rows.mean(), 0.06 * 1079, delta=1)


if __name__ == "__main__":
    unittest.main()
