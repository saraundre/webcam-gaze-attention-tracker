"""The dwell-time comparison on simulated people whose true answer is known."""

import unittest

import numpy as np

from gaze.calibration import fit
from video_study import analyse as A
from video_study import study as S
from video_study.click_check import task_clicks

WEIGHTS = np.array([[-0.25, 0.0], [0.0, 0.2], [0.0, -0.1], [0.1, 0.0], [0.0, 0.1]])


def simulated_person(shift=(0.0, 0.0), noise=0.0, minutes=8.0, seed=0) -> A.Person:
    """Features follow the gaze exactly, then the session's shift and per-frame noise are added."""
    rng = np.random.default_rng(seed)
    dots = np.array([(x, y) for y in (0.05, 0.5, 0.95) for x in (0.05, 0.5, 0.95)])
    fps = 10
    start = np.repeat(dots, 3 * fps, axis=0)
    gaze = np.repeat(rng.uniform(0.05, 0.95, (int(minutes * 60 / 0.5), 2)), fps // 2, axis=0)
    truth = np.vstack([start, gaze])
    moved = truth + rng.normal(0, noise, truth.shape) + 1e-9
    moved[len(start):] += shift
    features = (moved - 0.5) @ np.linalg.pinv(WEIGHTS) * A.SPREAD + [0.5, 0.4, 0.3, 2.0, -5.0]
    times = np.arange(len(truth)) / fps
    task = np.array(["dot_test"] * len(start) + [A.QUERIES[0]] * len(gaze))
    clicks = np.array([(k * 3 + 2.0, k) for k in range(9)], float)
    raw = np.c_[times, truth]
    return A.Person("P_X", "PC", np.array([50.0, 30.0]), 60.0, times, features, task, (task != "dot_test").astype(int), truth, dots, clicks, np.empty((0, 3)), raw)


class VideoStudyTests(unittest.TestCase):
    def test_eye_tracker_samples_are_averaged_around_each_frame(self):
        tobii = np.array([[0.0, 0.1, 0.2], [0.01, 0.3, 0.4], [0.5, np.nan, np.nan], [1.0, 0.9, 0.9]])
        out = A.at_frames(np.array([0.005, 0.5, 1.0]), tobii)
        np.testing.assert_allclose(out[0], [0.2, 0.3], atol=1e-9)
        self.assertTrue(np.isnan(out[1]).all())
        np.testing.assert_allclose(out[2], [0.9, 0.9], atol=1e-9)

    def test_calibration_uses_the_frames_before_the_click(self):
        p = simulated_person()
        x, y = A.calibration_points(p)
        self.assertEqual(len(x), 9)
        self.assertTrue(np.array_equal(y, p.dots))

    def test_share_weights_frames_by_their_seconds(self):
        points = np.array([[0.2, 0.9], [0.8, 0.1]])
        np.testing.assert_allclose(A.share(points, np.array([3.0, 1.0]), 0), 0.75, atol=1e-9)
        np.testing.assert_allclose(A.share(points, np.array([3.0, 1.0]), 1), 0.25, atol=1e-9)

    def test_a_gap_between_recordings_is_not_looking_time(self):
        seconds = A.durations(np.array([0.0, 0.1, 0.2, 60.0, 60.1]), np.array([0, 0, 0, 1, 1]))
        np.testing.assert_allclose(seconds.sum(), 0.5, atol=1e-9)

    def test_interval_score_fines_a_miss(self):
        np.testing.assert_allclose(A.interval_score(0.4, 0.6, 0.5), 0.2, atol=1e-9)
        np.testing.assert_allclose(A.interval_score(0.4, 0.6, 0.7), 0.2 + 40 * 0.1, atol=1e-9)

    def test_a_shared_shift_does_not_shrink_with_time_but_scatter_does(self):
        shifted = S.person_rows(simulated_person(shift=(0.15, 0.0)), None)["stretches"]
        self.assertTrue(shifted["320"][0] > 0.10)
        self.assertTrue(shifted["320"][1] < 0.01)
        noisy = S.person_rows(simulated_person(noise=0.05), None)["stretches"]
        self.assertTrue(noisy["320"][0] < 0.03 < noisy["10"][0] + 0.03)

    def test_new_error_at_every_point_gives_a_much_narrower_bar(self):
        (piece,) = S.person_rows(simulated_person(noise=0.05), None)["pieces"]
        points, personal = piece["left"]["points"], piece["left"]["factors"][2]
        self.assertTrue(points[1] - points[0] < 0.5 * (personal[1] - personal[0]))

    def test_a_larger_factor_never_narrows_the_bar_much(self):
        (piece,) = S.person_rows(simulated_person(noise=0.05), None)["pieces"]
        widths = [b[1] - b[0] for b in piece["left"]["factors"]]
        self.assertTrue(widths[-1] > widths[2] > widths[0])

    def test_score_coverage_and_width_come_from_the_same_widened_bar(self):
        score, covered, width = S.scores([0.5, 0.995], 1.0)
        self.assertEqual(covered, 1.0)
        np.testing.assert_allclose([score, width], [0.51, 0.51])
        score, covered, width = S.scores([0.4, 0.6], 0.71)
        self.assertEqual(covered, 0.0)
        np.testing.assert_allclose([score, width], [0.22 + 40 * 0.1, 0.22])

    def test_the_bar_size_with_the_best_score_is_chosen(self):
        entry = dict(webcam=0.5, truth=0.7, factors=[[0.5 - 0.1 * k, 0.5 + 0.1 * k] for k in range(len(S.FACTORS))])
        entry["same"] = entry["factors"]
        people = [dict(name="a", pieces=[dict(left=entry, top=entry)])]
        choice = S.choose(people)["left"]
        self.assertEqual(choice["personal"], 2)
        self.assertAlmostEqual(choice["one_size"], 0.2)

    def test_dots_at_the_end_remove_part_of_a_lasting_shift(self):
        p = simulated_person(shift=(0.15, 0.0))
        t = p.times[-1] + 1 + np.arange(270) / 10
        dots = np.repeat(p.dots, 30, axis=0)
        z = (dots + [0.15, 0.0] - 0.5) @ np.linalg.pinv(WEIGHTS) * A.SPREAD + [0.5, 0.4, 0.3, 2.0, -5.0]
        p.times, p.features = np.r_[p.times, t], np.r_[p.features, z]
        p.task, p.recording = np.r_[p.task, ["dot_test_final"] * 270], np.r_[p.recording, [2] * 270]
        p.tobii, p.final = np.r_[p.tobii, dots], np.c_[t, dots]
        (piece,) = S.person_rows(p, None)["pieces"]
        miss = abs(piece["left"]["webcam"] - piece["left"]["truth"])
        self.assertLess(abs(piece["both"]["left"]["webcam"] - piece["left"]["truth"]), 0.75 * miss)
        self.assertLess(abs(piece["shifted"]["left"] - piece["left"]["truth"]), 0.3 * miss)

    def test_a_gap_in_the_log_does_not_mix_two_dots(self):
        p = simulated_person()
        t = np.arange(90) / 10
        shown = np.repeat(p.dots[:3], 30, axis=0)
        p.times, p.task = t, np.array(["dot_test_final"] * 90)
        p.features = np.repeat([[1.0], [2.0], [3.0]], 30, axis=0) * np.ones(5)
        logged = (t < 3.0) | (t >= 5.5)  # the log misses the start of the second dot
        p.final = np.c_[t, shown][logged]
        rows, targets = A.end_points(p)
        # the second dot was logged for half a second only, too short to use
        np.testing.assert_allclose(targets, p.dots[[0, 2]])
        self.assertEqual([rows[0][0], rows[1][0]], [1.0, 3.0])

    def test_person_is_the_unit(self):
        result = S.over_people({"a": [0.0, 0.0, 0.0, 0.0], "b": [1.0]})
        np.testing.assert_allclose(result["mean"], 0.5, atol=1e-9)
        self.assertEqual(result["people"], 2)

    def test_only_separate_clicks_in_the_tasks_count(self):
        def click(ms, x, page):
            return dict(type="mouseclick", epoch=ms, screenX=x, screenY=100, webpage=f"/study/{page}.htm")

        log = [
            click(1000, 500, "tooth_abscess_instructions"),
            click(5000, 500, "tooth_abscess"),
            click(5300, 505, "tooth_abscess"),  # a double click
            click(5600, 900, "tooth_abscess"),
            click(9000, 900, "tooth_abscess_writing"),
        ]
        kept = task_clicks(log, np.array([1000, 1000]), np.array([50, 30]))
        np.testing.assert_allclose(kept[:, 0], [5.0, 5.6, 9.0])

    def test_the_model_recovers_the_simulated_gaze(self):
        p = simulated_person()
        x, y = A.calibration_points(p)
        estimate = fit(x, y, "iris+head", 0.001).predict(p.features[p.task != "dot_test"])
        self.assertTrue(np.abs(estimate - p.tobii[p.task != "dot_test"]).max() < 0.02)


if __name__ == "__main__":
    unittest.main()
