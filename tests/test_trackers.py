"""The second kind of tracker and the comparison, on simulated pictures and people."""

import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np

from gaze.calibration import fit
from tests.test_video_study import simulated_person
from video_study import analyse as A
from video_study import extra as X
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

    def test_a_pull_to_the_centre_does_not_hide_a_lasting_shift(self):
        """Offsets at the middle that never change within a person, seen through a tracker that sees only half of every movement."""
        rng, people = np.random.default_rng(0), []
        for k in range(8):
            pieces = []
            shift = rng.normal(0, 2.5)
            for q in range(5):
                truth = rng.normal(rng.uniform(0.3, 0.7), 0.1, 200)
                slope, middle = X.line_at_the_middle(0.5 + 0.5 * (truth - 0.5 + shift / 50), truth)
                pieces.append(dict(task=str(q), middle_cm=[middle * 50, None], slope=[slope, None]))
            people.append(dict(name=str(k), pieces=pieces))
        groups = [np.array(list(v.values())) for v in T.middles(people, 0).values()]
        self.assertGreater(X.repeatability(groups), 0.99)
        self.assertAlmostEqual(T.lasting_size(groups), np.std([g.mean() for g in groups], ddof=1), places=6)
        seen = T.slopes(people, 0)
        self.assertAlmostEqual(np.mean(seen["0"]), 0.5, places=6)
        pairs = [(g, np.array(seen[n])) for n, g in zip(seen, groups)]
        self.assertAlmostEqual(T.in_true_gaze(pairs), 2 * T.lasting_size(groups), places=6)  # half of the shift is seen, the border is off by all of it
        self.assertAlmostEqual(T.in_true_gaze([(0.3 * m, 0.3 * s) for m, s in pairs]), T.in_true_gaze(pairs), places=6)

    def test_a_shift_common_to_all_people_is_not_called_small(self):
        small, zero, large = dict(low=0.2, high=0.8), dict(low=-0.4, high=0.4), dict(low=1.2, high=2.5)
        self.assertEqual(T.is_lasting(small, zero, 0.8), "no")
        self.assertIn("common", T.is_lasting(small, large, 0.8))
        self.assertEqual(T.is_lasting(small, dict(low=1.2, high=2.0), 0.8), "a lasting shift that is common to all people")
        self.assertIn("not ruled out", T.is_lasting(small, dict(low=0.2, high=2.0), 0.8))
        self.assertIn("too little", T.is_lasting(large, zero, 0.4))
        self.assertEqual(T.is_lasting(large, zero, 0.8), "yes")

    def test_a_tracker_that_knows_nothing_about_the_person_adds_nothing(self):
        """The second tracker gives everybody the average share of the others in the same task."""
        rng, one = np.random.default_rng(5), []
        for k in range(33):
            pieces = []
            for q in range(6):
                truth = np.clip(rng.normal(0.8, 0.15), 0, 1)
                seen = float(np.clip(truth - abs(rng.normal(0, 0.12)) * (k % 5 == 0) * 3 + rng.normal(0, 0.04), 0, 1))
                pieces.append(dict(task=str(q), left_all_webcam_time=seen, left=dict(webcam=seen, truth=truth)))
            one.append(dict(name=str(k), pieces=pieces))
        two = []
        for p in one:
            guess = [np.mean([o["pieces"][q]["left_all_webcam_time"] for o in one if o is not p]) for q in range(6)]
            two.append(dict(name=p["name"], pieces=[dict(q, left_all_webcam_time=float(g)) for q, g in zip(p["pieces"], guess)]))
        before, X.DRAWS = X.DRAWS, 300
        try:
            found = T.warning(one, two)
        finally:
            X.DRAWS = before
        self.assertGreater(found["difference_and_error"]["value"], 0.3)
        self.assertEqual(found["adds"], "not shown")

    def test_a_tracker_with_errors_of_its_own_that_match_nothing_adds_nothing(self):
        """The second tracker says the task's average plus chance, so the answer rests on a real number."""
        rng, one, two = np.random.default_rng(6), [], []
        for k in range(33):
            pieces = []
            for q in range(6):
                truth = np.clip(rng.normal(0.8, 0.15), 0, 1)
                seen = float(np.clip(truth - abs(rng.normal(0, 0.12)) * (k % 5 == 0) * 3 + rng.normal(0, 0.04), 0, 1))
                pieces.append(dict(task=str(q), left_all_webcam_time=seen, left=dict(webcam=seen, truth=truth)))
            one.append(dict(name=str(k), pieces=pieces))
            two.append(dict(name=str(k), pieces=[dict(q, left_all_webcam_time=float(0.8 + rng.normal(0, 0.05))) for q in pieces]))
        before, X.DRAWS = X.DRAWS, 300
        try:
            found = T.warning(one, two)
        finally:
            X.DRAWS = before
        numbers = [found["what_the_second_tracker_adds"][k] for k in ("value", "low", "high")]
        self.assertTrue(np.isfinite(numbers).all())
        self.assertEqual(found["adds"], "not shown")

    def test_lasting_size_leaves_out_the_scatter_between_pieces(self):
        rng = np.random.default_rng(1)
        groups = [rng.normal(shift, 1.5, 6) for shift in rng.normal(0, 2.0, 4000)]
        self.assertAlmostEqual(T.lasting_size(groups), 2.0, delta=0.1)

    def test_two_trackers_with_the_same_shift_reach_the_expected_value(self):
        rng, seen, expected = np.random.default_rng(2), [], []
        for _ in range(60):
            shift = rng.normal(0, 2.0, 33)
            a, b = ([rng.normal(v, 2.0, 6) for v in shift] for _ in range(2))
            seen.append(T.rank([(x.mean(), y.mean()) for x, y in zip(a, b)]))
            expected.append(np.sqrt(T.of_the_average(a) * T.of_the_average(b)))
        self.assertAlmostEqual(np.mean(seen), np.mean(expected), delta=0.04)

    def test_what_a_second_tracker_adds_ignores_what_the_first_one_shows(self):
        rng = np.random.default_rng(3)
        known = rng.normal(size=4000)
        error = known + rng.normal(size=4000)
        nothing_new = known + 0.1 * rng.normal(size=4000)
        self.assertGreater(T.rank(list(zip(nothing_new, error))), 0.6)
        self.assertLess(abs(T.rank_held(list(zip(nothing_new, error, known)))), 0.06)

    def test_answers(self):
        self.assertEqual([T.answer(dict(low=a, high=b), 1, 1) for a, b in ((1.1, 2), (0.2, 0.9), (0.5, 1.5))], ["yes", "no", "unclear"])

    def test_the_average_of_two_opposite_errors_is_right(self):
        a = T.Session(np.array([[0.2, 0.2]]), np.zeros((9, 2)), np.zeros((9, 2)), np.empty((0, 2)), np.empty((0, 2)))
        b = replace(a, points=np.array([[0.4, 0.6]]))
        np.testing.assert_allclose(T.average([a, b]).points, [[0.3, 0.4]])


class WholeComparisonTests(unittest.TestCase):
    def test_files_out_of_time_order_give_the_right_answer(self):
        """Simulated people whose recordings lie in the file in another order than they were made."""
        from video_study import dataset as D

        with tempfile.TemporaryDirectory() as made:
            folder, eyes, net = (Path(made) / n for n in ("npz", "eyes", "network"))
            for f in (folder, eyes, net):
                f.mkdir()
            rng, names = np.random.default_rng(4), []
            for k in range(6):
                p = simulated_person(shift=(0.02 * (k - 2.5), 0.0), minutes=6.0, seed=k)
                half, last = len(p.times) // 2, 9 * 30  # the nine dots come back at the end, three seconds each
                clock = np.r_[p.times, p.times[-1] + 0.1 * np.arange(1, last + 1)]
                n = len(clock)
                recording = np.r_[np.where(p.task == "dot_test", 0, 1), np.full(last, 3)]
                recording[half : n - last] = 2
                order = np.argsort(-recording, kind="stable")
                screen, inner = np.array([1000.0, 600.0]), 1000.0
                dots = np.array([(x, y) for y in (40, 300, 560) for x in (40, 500, 960)]) / screen
                gaze = np.vstack([p.tobii, np.repeat(dots, 30, axis=0)])
                gaze[: 9 * 30] = np.repeat(dots, 30, axis=0)
                seen = gaze + np.where(recording[:, None] > 0, [0.02 * (k - 2.5), 0.0], 0.0)
                features = np.zeros((n, len(D.FEATURES)))
                features[:, A.COLUMNS] = (seen - 0.5) @ np.linalg.pinv(np.array([[-0.25, 0.0], [0.0, 0.2], [0.0, -0.1], [0.1, 0.0], [0.0, 0.1]])) * A.SPREAD + [0.5, 0.4, 0.3, 2.0, -5.0]
                name, times = f"P_{k}", clock + A.LAG["PC"]
                clicks = np.array([(d * 3 + 2.0, x, y, x, y, inner, 600.0) for d, (x, y) in enumerate(dots * screen)])
                np.savez(folder / f"{name}.npz", times=times[order], features=features[order], recording=recording[order],
                         recordings=np.array([("0", "dot_test", "0"), ("1", A.QUERIES[0], "0"), ("2", A.QUERIES[3], "0"), ("3", "dot_test_final", "0")]),
                         tobii=np.c_[clock, gaze], clicks=clicks, final_dots=np.c_[clock[n - last :], np.repeat(dots, 30, axis=0) * screen], page_offset=np.zeros(2),
                         screen_px=screen, screen_cm=np.array([50.0, 30.0]), distance_cm=60.0, setting="PC")
                grey = np.clip(np.rint(128 + 90 * (seen[:, :1] - 0.5) * np.linspace(-1, 1, 120) + 60 * (seen[:, 1:] - 0.5)), 0, 255)
                np.savez(eyes / f"{name}.npz", times=times[order], recording=recording[order], grey=grey.reshape(n, 2, 6, 10).astype(np.uint8)[order])
                line = np.c_[(seen - 0.5) * [0.8, 0.5], -np.ones(n)]
                np.savez(net / f"{name}.npz", times=times[order], recording=recording[order],
                         direction=(line / np.linalg.norm(line, axis=1, keepdims=True))[order], place_cm=np.tile([0.0, 0.0, 60.0], (n, 1)))
                names.append(dict(name=name))
            for step in ("test", "tune"):
                (folder / f"rows_{step}.json").write_text(json.dumps(names), encoding="utf-8")
            choices = T.tune(folder, eyes, net)
            before, T.CHOICES = (T.CHOICES, X.DRAWS), Path(made) / "choices.json"
            X.DRAWS = 50
            try:
                T.CHOICES.write_text(json.dumps(choices), encoding="utf-8")
                found = T.compare(folder, eyes, net, "test")
            finally:
                T.CHOICES, X.DRAWS = before
        self.assertTrue(all(c["gate"]["passed"] for k, c in choices.items() if k != T.PLAIN))
        self.assertLess(choices[T.NETWORK]["end_cm"], 3.5)
        for kind in (T.LANDMARKS, T.NETWORK):
            self.assertGreater(found[kind]["across"]["follow"]["mean"], 0.99)
            self.assertEqual(found[kind]["end_cm"]["people"], 6)
            self.assertAlmostEqual(found[kind]["across"]["lasting_shift_cm"]["value"], np.std(0.02 * 50 * np.arange(6), ddof=1), delta=0.35)
        pair = found["same_people"][f"{T.LANDMARKS} and {T.NETWORK}"]["across"]
        self.assertGreater(pair["everyone"]["value"], 0.99)
        self.assertGreater(pair["at_the_dots_at_the_end"]["value"], 0.99)
        self.assertEqual(found[T.AVERAGE]["across"]["lasting"], T.NONE)


class OwnAngles(unittest.TestCase):
    def test_sideways_comes_first_and_frames_are_in_order_of_time(self):
        import tempfile
        from pathlib import Path
        from types import SimpleNamespace

        from video_study.trackers_extra import own_angles

        with tempfile.TemporaryDirectory() as folder:
            np.savez(Path(folder) / "P_00.npz", times=np.array([2.0, 1.0]), pitch_yaw=np.radians([[3.0, 4.0], [1.0, 2.0]]))
            found = own_angles(SimpleNamespace(name="P_00"), Path(folder))
        np.testing.assert_allclose(found, [[2.0, 1.0], [4.0, 3.0]])


if __name__ == "__main__":
    unittest.main()
