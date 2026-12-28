import unittest

from gaze.dwell import EYES_CLOSED, NO_FACE, OFF_SCREEN, Smoother, Zones, frame_durations, summarise


class ZoneTests(unittest.TestCase):
    def test_corners_of_the_screen(self):
        z = Zones(2, 2)
        self.assertEqual([z.of(0, 0), z.of(0.99, 0), z.of(0, 0.99), z.of(1, 1)], ["r1c1", "r1c2", "r2c1", "r2c2"])

    def test_a_little_outside_counts_for_the_nearest_zone(self):
        z = Zones(2, 2, margin=0.15)
        self.assertEqual(z.of(-0.1, 0.2), "r1c1")
        self.assertEqual(z.of(1.1, 1.1), "r2c2")

    def test_far_outside_is_off_screen(self):
        z = Zones(2, 2, margin=0.15)
        self.assertEqual(z.of(1.2, 0.5), OFF_SCREEN)
        self.assertEqual(z.of(0.5, -0.2), OFF_SCREEN)

    def test_missing_numbers_are_off_screen(self):
        self.assertEqual(Zones().of(float("nan"), 0.5), OFF_SCREEN)


class DwellTests(unittest.TestCase):
    def test_a_known_sequence(self):
        # Ten frames a second: 2 s top left, 1 s bottom right, 0.5 s closed, 0.5 s away, 1 s top left.
        states = ["r1c1"] * 20 + ["r2c2"] * 10 + [EYES_CLOSED] * 5 + [OFF_SCREEN] * 5 + ["r1c1"] * 10
        s = summarise([i / 10 for i in range(50)], states, Zones(2, 2))
        self.assertAlmostEqual(s["seconds_total"], 5.0)
        self.assertAlmostEqual(s["seconds_on_screen"], 4.0)
        self.assertEqual(s["zones"]["r1c1"], {"seconds": 3.0, "share_of_on_screen": 0.75, "visits": 2, "longest_visit": 2.0})
        self.assertEqual(s["zones"]["r2c2"]["seconds"], 1.0)
        self.assertEqual(s["zones"]["r1c2"], {"seconds": 0.0, "share_of_on_screen": 0.0, "visits": 0, "longest_visit": 0.0})
        self.assertEqual((s["seconds_eyes_closed"], s["seconds_off_screen"], s["seconds_no_face"]), (0.5, 0.5, 0.0))

    def test_uneven_frames_are_weighted_by_time(self):
        s = summarise([0.0, 0.1, 0.3, 0.4], ["r1c1", "r1c2", "r1c1", "r1c1"], Zones(1, 2))
        self.assertAlmostEqual(s["zones"]["r1c2"]["seconds"], 0.2)

    def test_a_stalled_camera_adds_no_attention(self):
        self.assertEqual(frame_durations([0.0, 10.0, 10.1], longest=0.25), [0.25, 0.09999999999999964, 0.25])

    def test_nothing_recorded(self):
        s = summarise([], [], Zones())
        self.assertEqual(s["seconds_total"], 0)
        self.assertIsNone(s["zones"]["r1c1"]["share_of_on_screen"])

    def test_no_face_the_whole_time(self):
        s = summarise([0, 0.1, 0.2], [NO_FACE] * 3, Zones())
        self.assertAlmostEqual(s["seconds_no_face"], 0.3)
        self.assertEqual(s["seconds_on_screen"], 0)

    def test_time_must_not_run_backwards(self):
        with self.assertRaises(ValueError):
            frame_durations([1.0, 0.5])


class SmootherTests(unittest.TestCase):
    def test_one_wild_frame_is_ignored(self):
        s = Smoother(5)
        for _ in range(4):
            s.add(0.2, 0.2)
        self.assertEqual(s.add(0.9, 0.9), (0.2, 0.2))

    def test_reset_forgets(self):
        s = Smoother(5)
        s.add(0.2, 0.2)
        s.reset()
        self.assertEqual(s.add(0.8, 0.8), (0.8, 0.8))


if __name__ == "__main__":
    unittest.main()
