import unittest
import interface_flow as f

class FlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c,cls.g=f.inputs()

    def test_section(self):
        A,y,I,Ab,Q,b=f.properties(self.c)
        self.assertAlmostEqual(A,.51)
        self.assertAlmostEqual(Ab,.1875)
        self.assertTrue(0<y<f.DEPTH and I>0 and Q>0)
        self.assertAlmostEqual(b,.15)

    def test_gravity_only_limit(self):
        A,y,I,Ab,Q,b=f.properties(self.c)
        pts=[(0.,1.4)]*18
        q0,q1,_=f.interval(self.c,pts,0.,.6,12.24,1.,2.)
        self.assertAlmostEqual(q0,-12.24*(f.L/2-1)*Q/I)
        self.assertAlmostEqual(q1,-12.24*(f.L/2-2)*Q/I)

    def test_derivative_equilibrium(self):
        pts=self.g["top0_bottom8_delay1.5"]
        for x in (.2,.8,1.7,2.5,4.):
            h=1e-5
            p0,n0=f.resultants(x-h,self.c,pts,3600,.6,12.24)
            p1,n1=f.resultants(x+h,self.c,pts,3600,.6,12.24)
            q0,q1,_=f.interval(self.c,pts,3600,.6,12.24,x-h,x+h)
            self.assertAlmostEqual(((n1-n0)-(p1-p0))/(2*h),(q0+q1)/2,places=5)

    def test_integrated_balance(self):
        for pts in self.g.values():
            result,parts=f.screen(self.c,pts,3600,.6,12.24)
            p0,n0=f.resultants(0,self.c,pts,3600,.6,12.24)
            p1,n1=f.resultants(f.END,self.c,pts,3600,.6,12.24)
            self.assertAlmostEqual(result["end_signed_transfer_kN"],(n1-n0)-(p1-p0),places=8)
            self.assertGreaterEqual(result["end_abs_transfer_kN"]+1e-8,abs(result["end_signed_transfer_kN"]))

    def test_absolute_linear_integral(self):
        self.assertAlmostEqual(f.absolute_integral(-2,2,4),4)
        self.assertAlmostEqual(f.absolute_integral(-2,-4,3),9)
        self.assertAlmostEqual(f.absolute_integral(0,0,3),0)

    def test_case_counts(self):
        cases,parts,env=f.run(self.c,self.g)
        self.assertEqual((len(cases),len(parts),len(env)),(96,400,8))

if __name__=="__main__": unittest.main()
