import unittest
from opening_geometry import opening,run


class OpeningTests(unittest.TestCase):
    bed=[[0,0],[10,0]]
    soffit=[[0,4],[10,4]]

    def test_free(self):
        r=opening(self.bed,self.soffit,2)
        self.assertEqual(r["geometric_open_area_m2"],20)
        self.assertEqual(r["min_soffit_minus_stage_m"],2)
        self.assertEqual(r["contact_or_submerged_width_m"],0)

    def test_submerged(self):
        r=opening(self.bed,self.soffit,5,6)
        self.assertEqual(r["geometric_open_area_m2"],40)
        self.assertEqual(r["area_above_soffit_m2"],10)
        self.assertEqual(r["contact_or_submerged_width_m"],10)
        self.assertEqual(r["road_crest_minus_stage_m"],1)

    def test_touching_soffit(self):
        r=opening(self.bed,self.soffit,4)
        self.assertEqual(r["min_soffit_minus_stage_m"],0)
        self.assertEqual(r["contact_or_submerged_width_m"],10)
        self.assertEqual(r["area_above_soffit_m2"],0)

    def test_variable_soffit(self):
        r=opening(self.bed,[[0,2],[10,4]],3)
        self.assertAlmostEqual(r["geometric_open_area_m2"],27.5)
        self.assertAlmostEqual(r["contact_or_submerged_width_m"],5)

    def test_sloped_bed(self):
        r=opening([[0,0],[10,4]],[[0,5],[10,5]],2)
        self.assertAlmostEqual(r["geometric_open_area_m2"],5)

    def test_crossing_bed_and_soffit(self):
        r=opening([[0,0],[10,4]],[[0,2],[10,2]],3)
        self.assertAlmostEqual(r["geometric_open_area_m2"],5)
        self.assertAlmostEqual(r["uncapped_wetted_area_m2"],11.25)

    def test_dry(self):
        r=opening([[0,4],[10,4]],self.soffit,2)
        self.assertEqual(r["geometric_open_area_m2"],0)
        self.assertEqual(r["contact_or_submerged_width_m"],0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            opening([[1,0],[10,0]],self.soffit,2)
        with self.assertRaises(ValueError):
            opening(self.bed,[[0,4],[0,5]],2)
        with self.assertRaises(ValueError):
            opening(self.bed,self.soffit,float("nan"))
        with self.assertRaises(ValueError):
            run({"vertical_datum":"","source":"test"})


if __name__=="__main__":
    unittest.main()
