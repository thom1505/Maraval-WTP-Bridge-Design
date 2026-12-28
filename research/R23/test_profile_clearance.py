"""Unit tests for the research-only R23 sectional geometry screen."""
import math
import unittest
from profile_clearance import (section_polygon, signed_boundary_distance, segment_distance,
                               rise_fraction, screen_section, min_spacing, run)

CONFIG = dict(top_flange_thickness_m=.2, bottom_flange_thickness_m=.25,
              top_flange_width_m=.75, bottom_flange_width_m=.75, web_width_m=.15)
POINTS = [(row, (i-(n-1)/2)*40, 1350+depth)
          for row,n,depth in [(1,8,57.6),(2,10,97.6)] for i in range(n)]


class ClearanceTests(unittest.TestCase):
    def setUp(self):
        self.poly = section_polygon(CONFIG)

    def test_signed_distance(self):
        self.assertAlmostEqual(signed_boundary_distance(0, 800, self.poly), 75)
        self.assertAlmostEqual(signed_boundary_distance(100, 800, self.poly), -25)
        self.assertAlmostEqual(signed_boundary_distance(100, 1350, self.poly), 0)
        self.assertAlmostEqual(segment_distance(3, 4, (0, 0), (0, 2)), math.sqrt(13))

    def test_profiles(self):
        for shape in ("linear", "parabolic", "harped"):
            self.assertEqual(rise_fraction(shape, 0), 1)
            self.assertEqual(rise_fraction(shape, 12.5), 0)
            self.assertAlmostEqual(rise_fraction(shape, 3), rise_fraction(shape, 22))
        self.assertAlmostEqual(rise_fraction("linear", 6.25), .5)
        self.assertAlmostEqual(rise_fraction("parabolic", 6.25), .25)
        self.assertEqual(rise_fraction("harped", 6.25), 0)
        with self.assertRaises(ValueError):
            rise_fraction("linear", -1)

    def test_straight_and_raised(self):
        cover, outside, failed, _ = screen_section(POINTS, self.poly, 0)
        self.assertAlmostEqual(cover, 50)
        self.assertEqual((outside, failed), (0, 0))
        cover, outside, failed, _ = screen_section(POINTS, self.poly, 200)
        self.assertAlmostEqual(cover, -110)
        self.assertEqual((outside, failed), (10, 18))
        self.assertAlmostEqual(min_spacing(POINTS), 24.8)

    def test_sampled_sweep(self):
        summaries, samples, ends = run(CONFIG, POINTS, stations=5)
        self.assertEqual((len(summaries),len(samples),len(ends)), (10,50,180))
        self.assertEqual(summaries[0]["failing_half_span_samples"], 0)
        self.assertEqual(summaries[2]["max_centers_outside"], 10)
        self.assertEqual(summaries[-2]["first_passing_station_m"], 6.25)


if __name__ == "__main__":
    unittest.main()
