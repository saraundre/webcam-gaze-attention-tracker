"""The second kind of tracker and the comparison, on simulated pictures and people."""

import json
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np

from gaze.calibration import fit
from tests.test_video_study import simulated_person
from video_study import analyse as A
from video_study import eye_pixels as E
from video_study import network as N
from video_study import trackers as T

# Simulated pictures put through WebGazer's own functions in Chrome 159.
REFERENCE = json.loads((Path(__file__).parent / "webgazer_reference.json").read_text(encoding="utf-8"))


class EyePixelTests(unittest.TestCase):
    def test_brightness_step_is_the_one_of_webgazer(self):
        grey = np.array([r["grey"] for r in REFERENCE])
        np.testing.assert_allclose(E.even_out(grey), [r["even"] for r in REFERENCE], atol=1e-3)

    def test_small_grey_eyes_are_close_to_the_browser(self):
        mine = np.array([E.small_grey(np.array(r["bgr"], np.uint8).reshape(r["height"], r["width"], 3)).ravel() for r in REFERENCE])
        browser = np.array([r["grey"] for r in REFERENCE])
        self.assertGreater(np.corrcoef(mine.ravel(), browser.ravel())[0, 1], 0.99)
        self.assertLess(np.abs(mine.astype(int) - browser).mean(), 4)

    def test_box_runs_from_the_upper_to_the_lower_lid(self):
        points = np.zeros((478, 2))
        upper, lower = E.EYES["left"]
        points[list(upper)] = [(100.4 + k, 50.5) for k in range(len(upper))]
        points[list(lower)] = [(98 + 3 * k, 60.2) for k in range(len(lower))]
        self.assertEqual(E.eye_box(points, "left"), (100, 51, 22, 9))

    def test_parts_outside_the_picture_are_black(self):
        patch = E.cut_out(np.full((10, 10, 3), 200, np.uint8), (-2, 8, 4, 4))
        self.assertEqual(patch[:, :, 0].tolist(), [[0, 0, 200, 200]] * 2 + [[0] * 4] * 2)


class NetworkTests(unittest.TestCase):
    """The way from the picture to the network and back. The network itself is not needed here."""

    def setUp(self):
        import cv2

        self.cam = N.camera(640, 480)
        self.rotation = cv2.Rodrigues(np.array([0.1, -0.2, 0.05]))[0]
        place = np.array([80.0, -40.0, 600.0])
        self.face = N.FACE_MM @ self.rotation.T + place
        seen = self.face @ self.cam.T
        self.points = seen[:, :2] / seen[:, 2:]
        self.sight = np.array([0.2, 0.1, -1.0]) / np.linalg.norm([0.2, 0.1, -1.0])

    def test_head_is_found_from_six_points(self):
        rotation, middle = N.find_head(self.points, self.cam)
        np.testing.assert_allclose(rotation, self.rotation, atol=1e-6)
        np.testing.assert_allclose(middle, (self.face[:4].mean(0) + self.face[4:].mean(0)) / 2, atol=1e-4)

    def test_face_lands_in_the_middle_of_the_new_picture(self):
        rotation, middle = N.find_head(self.points, self.cam)
        _, change = N.upright_view(rotation, middle, self.cam)
        spot = change @ (self.cam @ middle / middle[2])
        np.testing.assert_allclose(spot[:2] / spot[2], N.SIZE / 2, atol=1e-6)

    def test_line_of_sight_comes_back_unchanged(self):
        turn, _ = N.upright_view(*N.find_head(self.points, self.cam), self.cam)
        v = turn @ -self.sight
        angles = np.array([np.arcsin(v[1]), np.arctan2(v[0], v[2])])
        np.testing.assert_allclose(N.direction(angles, turn), self.sight, atol=1e-9)


class TrackerTests(unittest.TestCase):
    def test_calibration_equals_the_one_of_the_program(self):
        rng = np.random.default_rng(0)
        x, y = rng.normal(0.5, 0.2, (9, 5)), rng.uniform(0, 1, (9, 2))
        new = rng.normal(0.5, 0.2, (20, 5))
        np.testing.assert_allclose(T.Line(x, y, T.LAND).predict(new), fit(x, y).predict(new), atol=1e-9)

    def test_webgazer_setting_has_no_free_level(self):
        rng = np.random.default_rng(0)
        x, y = rng.uniform(0, 255, (9, 120)), rng.uniform(0, 1, (9, 2))
        line = T.Line(x, y, T.WEBGAZER)
        np.testing.assert_allclose(line.predict(np.zeros((1, 120))), 0, atol=1e-12)
        weights = np.linalg.solve(x.T @ x + 1e-5 * np.eye(120), x.T @ y)
        np.testing.assert_allclose(line.predict(x), x @ weights, atol=1e-4)

    def test_a_shift_of_the_session_is_found_and_taken_away(self):
        p = simulated_person(shift=(0.1, 0.0), minutes=8.0)
        half = len(p.times) // 2
        task = p.task.copy()
        task[half:] = A.QUERIES[3]
        p = replace(p, task=task)
        row = T.score(p, T.run(p, p.features, T.LAND))
        self.assertEqual(len(row["pieces"]), 2)
        for piece in row["pieces"]:
            self.assertGreater(piece["shift_cm"][0], 3)
            before, after = (abs(piece["left"][k] - piece["left"]["truth"]) for k in ("webcam", "without_shift"))
            self.assertLess(after, before / 2)

    def test_the_average_of_two_opposite_errors_is_right(self):
        a = T.Session(np.array([[0.2, 0.2]]), np.zeros((9, 2)), np.zeros((9, 2)), np.empty((0, 2)), np.empty((0, 2)))
        b = replace(a, points=np.array([[0.4, 0.6]]))
        np.testing.assert_allclose(T.average([a, b]).points, [[0.3, 0.4]])


if __name__ == "__main__":
    unittest.main()
