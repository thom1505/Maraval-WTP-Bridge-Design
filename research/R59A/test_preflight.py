import copy
import unittest
from check_survey_inputs import check


def fixture():
    section = {"river_station_m":100,"survey_reference":"test only","manning_n":0.035,
               "left_bank_m":1,"right_bank_m":2,
               "station_elevation":[[0,3],[1,1],[2,1],[3,3]]}
    other = copy.deepcopy(section)
    other["river_station_m"] = 90
    return {"units":"SI","control":{"horizontal_crs":"test","vertical_datum":"test datum",
             "benchmark_id":"test","benchmark_elevation_m":10,"survey_reference":"test"},
            "flow":{"discharge_m3s":10,"discharge_source":"test","boundary_type":"known_stage",
                    "downstream_stage_m":2,"stage_vertical_datum":"test datum","boundary_source":"test"},
            "structure":{"clear_opening_m":20,"low_chord_elevation_m":5,
                         "vertical_datum":"test datum","survey_reference":"test"},
            "sections":[section,other]}


class PreflightTests(unittest.TestCase):
    def test_complete(self):
        self.assertEqual(check(fixture()), [])

    def test_empty(self):
        self.assertTrue(check({}))

    def test_datum_mismatch(self):
        d=fixture()
        d["flow"]["stage_vertical_datum"]="different"
        self.assertTrue(any("reconcile" in e for e in check(d)))

    def test_section_order(self):
        d=fixture()
        d["sections"].reverse()
        self.assertTrue(any("decrease" in e for e in check(d)))

    def test_nonfinite_and_bank(self):
        d=fixture()
        d["flow"]["discharge_m3s"]=float("nan")
        d["sections"][0]["right_bank_m"]=9
        self.assertGreaterEqual(len(check(d)),2)

    def test_normal_depth_needs_evidence(self):
        d=fixture()
        d["flow"]["boundary_type"]="normal_depth"
        self.assertTrue(any("energy_slope" in e for e in check(d)))


if __name__ == "__main__":
    unittest.main()
