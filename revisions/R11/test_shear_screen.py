import json
import unittest
from pathlib import Path
from shear_screen import point_shear, shear_envelope, screen
from hl93_screen import envelope_at, vehicles, LANE, IM, MP


class ShearTests(unittest.TestCase):
    def test_point_limits(self):
        self.assertAlmostEqual(point_shear(20, 4, 4, 100, -1), -20)
        self.assertAlmostEqual(point_shear(20, 4, 4, 100, 1), 80)
        self.assertAlmostEqual(point_shear(20, 4, 2, 100, 1), -10)
        self.assertAlmostEqual(point_shear(20, 4, 6, 100, 1), 70)
        self.assertEqual(point_shear(20, 4, 21, 100, 1), 0)

    def test_mirror(self):
        for x in (0.5, 1, 1.5):
            a, b = shear_envelope(20, x)
            c, d = shear_envelope(20, 20 - x)
            self.assertAlmostEqual(a[0], -d[0], places=7)
            self.assertAlmostEqual(b[0], -c[0], places=7)

    def test_support_limit_matches_r09(self):
        for span in (15, 20, 25, 30):
            high = shear_envelope(span, 0.00001)[1][0]
            reaction = envelope_at(span, 0, "left_reaction")["live_with_IM_and_MP"]
            self.assertLess(abs(high - reaction), 0.01)

    def test_translation_samples_inside_envelope(self):
        span, x = 20, 1
        low, high = shear_envelope(span, x)
        for _, axles in vehicles():
            for i in range(-50, 211):
                start = i / 10
                axle = sum(point_shear(span, x, start + d, p, 1) for d, p in axles)
                value = MP * ((1 + IM) * axle + LANE * (span / 2 - x))
                self.assertGreaterEqual(value + 1e-7, low[0])
                self.assertLessEqual(value - 1e-7, high[0])

    def test_factoring(self):
        path = Path(__file__).resolve().parent.parent / "R10" / "trial_inputs.json"
        inputs = json.loads(path.read_text(encoding="utf-8"))
        result = screen(inputs, 20, 1, 0.35)
        permanent = (1.25 * (11.25 + 7.5 + 2) + 1.5 * 2.5875) * 9
        self.assertAlmostEqual(result["factored_max_kN"],
                               permanent + 1.75 * result["live_max_kN_IM_MP"])
        self.assertAlmostEqual(screen(inputs, 20, 1, 0)["factored_min_kN"], permanent)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            shear_envelope(20, 20)
        with self.assertRaises(ValueError):
            screen({}, 20, 1, 1.1)


if __name__ == "__main__":
    unittest.main()
