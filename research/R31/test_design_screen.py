import unittest
from design_screen import calculate

class ScreenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = calculate()

    def test_grid(self):
        self.assertEqual(len(self.rows), 9)
        self.assertEqual({r['trial_span_m'] for r in self.rows}, {15., 20., 25.})

    def test_prior_20m_screen(self):
        row = next(r for r in self.rows if r['trial_span_m'] == 20 and
                   r['assumed_live_share'] == .35)
        # Rounded baseline from the earlier R10 screening calculation.
        self.assertAlmostEqual(row['factored_trial_girder_moment_kNm'], 3028.5, delta=.2)
        self.assertAlmostEqual(row['factored_trial_girder_support_shear_kN'], 635.4, delta=.2)

    def test_demand_increases_in_this_grid(self):
        for share in (.25, .35, .45):
            moments = [r['factored_trial_girder_moment_kNm'] for r in self.rows
                       if r['assumed_live_share'] == share]
            self.assertEqual(moments, sorted(moments))

if __name__ == '__main__':
    unittest.main()
