import json
import unittest
from pathlib import Path
from alignment_envelope import envelope, checked_inputs


class EnvelopeTests(unittest.TestCase):
    def test_incompatible_example(self):
        e = envelope(18, 1, 1.4, 17.532, 17.663, 20, 20, 8)
        self.assertAlmostEqual(e["clearance_top_m"], 20.4)
        self.assertAlmostEqual(e["interval_upper_m"], 19.132)
        self.assertAlmostEqual(e["interval_gap_m"], 1.268)
        self.assertAlmostEqual(e["left_run_at_clearance_top_m"], 35.85)
        self.assertFalse(e["interval_exists"])

    def test_compatible_example(self):
        e = envelope(16.5, 1, 1.4, 17.532, 17.663, 20, 20, 8)
        self.assertTrue(e["interval_exists"])

    def test_disjoint_tie_intervals(self):
        e = envelope(0, 0, 1, 10, 20, 1, 1, 5)
        self.assertFalse(e["interval_exists"])

    def test_invalid(self):
        for args in [(18, 1, 1.4, 17, 17, 0, 20, 8),
                     (float("nan"), 1, 1.4, 17, 17, 20, 20, 8),
                     (18, -1, 1.4, 17, 17, 20, 20, 8)]:
            with self.assertRaises(ValueError):
                envelope(*args)

    def test_blank_template_rejected(self):
        data = json.loads(Path(__file__).with_name("inputs.template.json").read_text())
        with self.assertRaises(ValueError):
            checked_inputs(data)

    def test_review_and_datum_gate(self):
        data = {
            "survey": dict(reviewed=True, source="test", datum_id="A", benchmark_id="B",
                           left_tie_m=17, right_tie_m=17, left_run_m=20, right_run_m=20),
            "hydraulics": dict(reviewed=True, source="test", datum_id="B", design_water_m=17),
            "criteria": dict(reviewed=True, source="test", freeboard_m=1,
                             structural_depth_m=1.4, grade_limit_pct=8)}
        with self.assertRaises(ValueError):
            checked_inputs(data)
        data["hydraulics"]["datum_id"] = "A"
        self.assertTrue(checked_inputs(data)["interval_exists"] is False)


if __name__ == "__main__":
    unittest.main()
