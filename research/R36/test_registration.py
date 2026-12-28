import unittest
import numpy as np
from register_profile import fit_affine, transform_point, project_station


class RegistrationTests(unittest.TestCase):
    def test_affine_and_check(self):
        pts = [dict(role=role, x_pt=x, y_pt=y, easting_m=100+2*x, northing_m=200-2*y)
               for role, x, y in [("fit", 0, 0), ("fit", 10, 0), ("fit", 0, 10), ("check", 7, 8)]]
        coef, fit, check = fit_affine(pts)
        np.testing.assert_allclose(transform_point([3, 4], coef), [106, 192])
        self.assertLess(max(check), 1e-8)
        station, offset = project_station(np.array([3., 4.]), np.array([[0., 0.], [10., 0.]]))
        self.assertAlmostEqual(station, 3)
        self.assertAlmostEqual(offset, 4)

    def test_missing_controls(self):
        with self.assertRaises(ValueError):
            fit_affine([])


if __name__ == "__main__":
    unittest.main()
