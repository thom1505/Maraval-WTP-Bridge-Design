import unittest
import development_benchmark as d

class BenchmarkTests(unittest.TestCase):
    def test_fhwa_example_units(self):
        for k,expected_inches in ((1.6,124.7),(2.,155.8)):
            length=d.length_m(264.4*d.KSI_MPA,162.83*d.KSI_MPA,.5*25.4,k)
            self.assertAlmostEqual(length/.0254,expected_inches,delta=.2)

    def test_transfer_length(self):
        self.assertAlmostEqual(d.transfer_m(15.2),.912)
        with self.assertRaises(ValueError): d.transfer_m(0)

    def test_area(self):
        self.assertAlmostEqual(d.area_benchmark(3600,120),1200)
        self.assertAlmostEqual(d.area_benchmark(3200,100),1280)
        with self.assertRaises(ValueError): d.area_benchmark(3600,200)

    def test_lengths_and_invalid_inputs(self):
        a=d.length_m(1750,1142.857,15.2,1.6)
        self.assertAlmostEqual(d.length_m(1750,1142.857,15.2,2)/a,1.25)
        with self.assertRaises(ValueError): d.length_m(1000,1200,15.2,1.6)

    def test_group_policy_and_delay(self):
        groups=d.schedules(d.HERE.parent/"R25"/"strand_schedule.csv")
        lengths,cases,detail,zone=d.run(groups)
        self.assertEqual((len(lengths),len(cases),len(zone)),(12,528,6))
        def find(name,policy):
            return next(r for r in cases if r["schedule"]==name and r["policy"]==policy
                        and r["force_kN"]==3600 and r["assumed_fps_MPa"]==1750
                        and r["station_from_end_m"]==4)
        self.assertEqual(find("fully_bonded",d.POLICIES[0])["strands_meeting_development_length"],18)
        self.assertEqual(find("top0_bottom8_delay1.5",d.POLICIES[0])["strands_meeting_development_length"],10)
        self.assertEqual(find("top0_bottom8_delay1.5",d.POLICIES[1])["strands_meeting_development_length"],0)

if __name__=="__main__": unittest.main()
