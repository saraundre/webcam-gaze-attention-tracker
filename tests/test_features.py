import unittest

import numpy as np

from gaze.features import describe, eyes_closed, head_angles
from tests.helpers import face, head_matrix


class Features(unittest.TestCase):
    def test_iris_position_is_measured_in_eye_widths(self):
        found = describe(face(iris_x=0.1, iris_y=-0.04, lids=0.3))
        self.assertAlmostEqual(found["iris_x"], 0.1)
        self.assertAlmostEqual(found["iris_y"], -0.04)
        self.assertAlmostEqual(found["lid_opening"], 0.3)

    def test_size_place_and_tilt_of_the_face_do_not_matter(self):
        plain = describe(face(iris_x=0.1, iris_y=0.05))
        moved = describe(face(iris_x=0.1, iris_y=0.05, scale=25, centre=(200, 500), tilt=20))
        for name in ("iris_x", "iris_y", "lid_opening"):
            self.assertAlmostEqual(plain[name], moved[name])

    def test_head_angles_come_back(self):
        for yaw, pitch, roll in ((0, 0, 0), (20, 0, 0), (0, -15, 0), (0, 0, 10), (12, 8, -5)):
            np.testing.assert_allclose(head_angles(head_matrix(yaw, pitch, roll)), (yaw, pitch, roll), atol=1e-9)

    def test_closed_eyes(self):
        self.assertTrue(eyes_closed(describe(face(lids=0.05))))
        self.assertFalse(eyes_closed(describe(face(lids=0.3))))

    def test_missing_lids_count_as_closed(self):
        self.assertTrue(eyes_closed({"lid_opening": float("nan")}))


if __name__ == "__main__":
    unittest.main()
