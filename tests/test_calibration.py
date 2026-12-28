import tempfile
import unittest
from pathlib import Path

import numpy as np

from gaze.calibration import Calibration, fit
from gaze.features import describe, vector
from gaze.screen import dot_positions
from tests.helpers import looking_at


def data(points):
    return np.array([vector(describe(looking_at(*p))) for p in points]), np.array(points)


class CalibrationTests(unittest.TestCase):
    def test_finds_new_points_after_calibration(self):
        x, y = data(dot_positions(4, 4))
        new_x, new_y = data([(0.2, 0.7), (0.5, 0.5), (0.9, 0.1)])
        error = np.abs(fit(x, y, ridge=1e-6).predict(new_x) - new_y)
        self.assertLess(error.max(), 0.01)

    def test_default_strength_stays_close(self):
        x, y = data(dot_positions(4, 4))
        self.assertLess(np.abs(fit(x, y).predict(x) - y).max(), 0.12)

    def test_very_strong_ridge_answers_the_average_point(self):
        x, y = data(dot_positions(3, 3))
        np.testing.assert_allclose(fit(x, y, ridge=1e9).predict(x), np.tile(y.mean(0), (9, 1)), atol=1e-6)

    def test_save_and_load(self):
        x, y = data(dot_positions(3, 3))
        model = fit(x, y)
        with tempfile.TemporaryDirectory() as folder:
            model.save(Path(folder) / "c.json")
            again = Calibration.load(Path(folder) / "c.json")
        np.testing.assert_allclose(again.predict(x), model.predict(x))

    def test_bad_input_is_refused(self):
        x, y = data(dot_positions(3, 3))
        with self.assertRaises(ValueError):
            fit(x[:2], y[:2])
        with self.assertRaises(ValueError):
            fit(x[:5], y[:4])
        x[0, 0] = np.nan
        with self.assertRaises(ValueError):
            fit(x, y)


class Dots(unittest.TestCase):
    def test_dots_cover_the_screen_once_and_do_not_run_in_reading_order(self):
        dots = dot_positions(4, 4)
        self.assertEqual(len(set(dots)), 16)
        self.assertNotEqual(dots, sorted(dots, key=lambda d: (d[1], d[0])))
        self.assertAlmostEqual(min(d[0] for d in dots), 0.06)
        self.assertAlmostEqual(max(d[1] for d in dots), 0.94)


if __name__ == "__main__":
    unittest.main()
