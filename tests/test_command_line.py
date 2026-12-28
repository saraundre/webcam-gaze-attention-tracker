"""The command line on a simulated camera."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

from gaze import __main__ as program
from gaze.calibration import fit
from gaze.features import describe, vector
from gaze.screen import dot_positions
from tests.helpers import looking_at


class FakeReader:
    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass

    def read(self, picture):
        return looking_at(0.2, 0.2)


def frames(count, error=None):
    for i in range(count):
        yield i / 30, np.zeros((1, 1, 3), np.uint8)
    if error:
        raise error


class Tracking(unittest.TestCase):
    def run_program(self, camera, *extra):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            dots = dot_positions(4, 4)
            model = fit(np.array([vector(describe(looking_at(*d))) for d in dots]), np.array(dots))
            model.save(folder / "calibration.json")
            said, warned = io.StringIO(), io.StringIO()
            with (
                mock.patch.object(program, "FaceReader", FakeReader),
                mock.patch.object(program, "camera_frames", lambda source: camera),
                contextlib.redirect_stdout(said),
                contextlib.redirect_stderr(warned),
            ):
                code = program.main(
                    ["track", "--calibration", str(folder / "calibration.json"), "--out", str(folder / "out"), *extra]
                )
            saved = sorted(p.name for p in (folder / "out").glob("*"))
        return code, warned.getvalue(), saved

    def test_full_recording(self):
        code, warned, saved = self.run_program(frames(200), "--seconds", "3")
        self.assertEqual((code, warned), (0, ""))
        self.assertEqual(saved, ["attention.png", "gaze.csv", "summary.json"])

    def test_camera_that_stops_is_saved_and_reported(self):
        code, warned, saved = self.run_program(frames(60), "--seconds", "10")
        self.assertEqual(code, 1)
        self.assertIn("stopped after 2.0 s", warned)
        self.assertEqual(len(saved), 3)

    def test_an_error_does_not_lose_the_recording(self):
        code, warned, saved = self.run_program(frames(60, ValueError("broken picture")))
        self.assertEqual(code, 1)
        self.assertIn("broken picture", warned)
        self.assertEqual(len(saved), 3)

    def test_wrong_options_are_refused(self):
        for bad in (["calibrate", "--dots", "1x9"], ["track", "--seconds", "0"], ["track", "--zones", "two"]):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                program.main(bad)

    def test_tracking_without_a_calibration(self):
        with contextlib.redirect_stderr(io.StringIO()) as said:
            code = program.main(["track", "--calibration", "does_not_exist.json"])
        self.assertEqual(code, 2)
        self.assertIn("calibrate", said.getvalue())


if __name__ == "__main__":
    unittest.main()
