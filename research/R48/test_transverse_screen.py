import math
import csv
from pathlib import Path
import unittest
from transverse_screen import (S,DECK_WIDTH,SUPPORTS,LANE_WIDTH,reactions,
    lane_reactions,wheel_reactions,placements,calculate,load_r09,illustrative_mu)


def fe_reactions(x):
    """Independent Euler-Bernoulli beam stiffness check, EI=1."""
    nodes=sorted({-DECK_WIDTH/2,*SUPPORTS,DECK_WIDTH/2,x})
    n=2*len(nodes)
    k=[[0.]*n for _ in range(n)]
    for i,(a,b) in enumerate(zip(nodes,nodes[1:])):
        l=b-a
        local=[[12,6*l,-12,6*l],[6*l,4*l*l,-6*l,2*l*l],
               [-12,-6*l,12,-6*l],[6*l,2*l*l,-6*l,4*l*l]]
        for r in range(4):
            for c in range(4):
                k[2*i+r][2*i+c]+=local[r][c]/l**3
    f=[0.]*n
    f[2*nodes.index(x)]=-1.
    fixed={2*nodes.index(s) for s in SUPPORTS}
    free=[i for i in range(n) if i not in fixed]
    a=[[k[i][j] for j in free]+[f[i]] for i in free]
    for col in range(len(free)):
        pivot=max(range(col,len(free)),key=lambda r:abs(a[r][col]))
        a[col],a[pivot]=a[pivot],a[col]
        div=a[col][col]
        if abs(div)<1e-12:
            raise ValueError("Singular stiffness")
        a[col]=[v/div for v in a[col]]
        for row in range(len(free)):
            if row!=col:
                m=a[row][col]
                a[row]=[u-m*v for u,v in zip(a[row],a[col])]
    d=[0.]*n
    for i,row in zip(free,a):
        d[i]=row[-1]
    return tuple(sum(k[2*nodes.index(s)][j]*d[j] for j in range(n))
                 -f[2*nodes.index(s)] for s in SUPPORTS)


class TransverseTests(unittest.TestCase):
    def test_supports(self):
        for i,x in enumerate(SUPPORTS):
            for j,r in enumerate(reactions(x)):
                self.assertAlmostEqual(r,1. if i==j else 0.,places=12)

    def test_independent_stiffness(self):
        for x in (-1.65,-1.45,-1.2,-.8,-.2,0.,.3,.9,1.2,1.5,1.65):
            for a,b in zip(reactions(x),fe_reactions(x)):
                self.assertAlmostEqual(a,b,places=8)

    def test_equilibrium(self):
        for i in range(101):
            x=DECK_WIDTH*(i/100-.5)
            r=reactions(x)
            self.assertAlmostEqual(sum(r),1.,places=12)
            self.assertAlmostEqual(sum(s*v for s,v in zip(SUPPORTS,r)),x,places=12)

    def test_symmetry(self):
        for x in (.1,.7,1.4,1.65):
            for a,b in zip(reactions(x),reversed(reactions(-x))):
                self.assertAlmostEqual(a,b,places=12)

    def test_lane_and_wheels(self):
        for c in (-.126,0.,.126):
            r=lane_reactions(c)
            self.assertAlmostEqual(sum(r),1.,places=12)
            self.assertAlmostEqual(sum(s*v for s,v in zip(SUPPORTS,r)),c,places=12)
        for c in (-.4308,0.,.4308):
            r=wheel_reactions(c)
            self.assertAlmostEqual(sum(r),1.,places=12)
            self.assertAlmostEqual(sum(s*v for s,v in zip(SUPPORTS,r)),c,places=12)

    def test_extrema_against_dense_sweep(self):
        for i,((wmin,wmax),(lmin,lmax)) in enumerate(placements()):
            for j in range(1001):
                cw=-.4308+.8616*j/1000
                cl=-(DECK_WIDTH-LANE_WIDTH)/2+(DECK_WIDTH-LANE_WIDTH)*j/1000
                w,l=wheel_reactions(cw)[i],lane_reactions(cl)[i]
                self.assertLessEqual(w,wmax[0]+1e-9)
                self.assertGreaterEqual(w,wmin[0]-1e-9)
                self.assertLessEqual(l,lmax[0]+1e-9)
                self.assertGreaterEqual(l,lmin[0]-1e-9)

    def test_r32_baseline(self):
        r09=load_r09()
        path=Path(__file__).resolve().parent.parent/"R32"/"trial_screen.csv"
        with path.open(newline="") as f:
            rows=list(csv.DictReader(f))
        for row in rows:
            if float(row["assumed_live_share"])!=.45:
                continue
            span=float(row["span_m"])
            live=.45*r09.envelope_at(span,span/2,"moment")["live_with_IM_and_MP"]
            self.assertAlmostEqual(illustrative_mu(span,live),float(row["trial_midspan_Mu_kNm"]),places=6)

    def test_result_symmetry(self):
        rows=calculate()
        self.assertEqual(len(rows),9)
        for i in (0,3,6):
            self.assertAlmostEqual(rows[i]["illustrative_ratio"],rows[i+2]["illustrative_ratio"])
        self.assertGreater(rows[-1]["illustrative_ratio"],1)


if __name__=="__main__":
    unittest.main()
