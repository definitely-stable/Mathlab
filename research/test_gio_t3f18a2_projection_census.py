"""F18-A2: original projection census and exact two-sided Moore defects."""
from itertools import product
import unittest
from gio_t3d4_few_outliers import original_source_case
from gio_t3d7_local_psd_rowtop import source_local_constants
from test_gio_t3f17c2_incidence_kernel import rows, forbidden
from test_gio_t3f18a1_pencil_moments import projections


def census(flags):
    flags=set(flags)
    R,S=rows(flags)
    universe=set(product(R,S))
    # Middle-first direct construction from accepted A1.
    buckets=projections(flags)
    projected=set(buckets)
    # Independent endpoint-first original incidence intersection oracle.
    oracle={}
    for q,z in universe:
        if (q,z) in flags:
            continue
        choices={(p,l) for l in R[q] for p in S[z] if (p,l) in flags}
        if choices:
            oracle[q,z]=choices
    assert buckets==oracle
    assert not projected&flags
    assert all(len(v)==1 for v in buckets.values())
    assert len(projected)==sum((len(S[l])-1)*(len(R[p])-1) for p,l in flags)
    missing=universe-flags-projected
    assert len(universe)==len(flags)+len(projected)+len(missing)
    return R,S,projected,missing


def regular_census(flags,s,t):
    R,S,projected,missing=census(flags)
    P,L,N=len(R),len(S),len(flags)
    assert all(len(v)==t+1 for v in R.values())
    assert all(len(v)==s+1 for v in S.values())
    assert N==P*(t+1)==L*(s+1)
    assert len(projected)==N*s*t
    dL=L-(t+1)*(s*t+1)
    dP=P-(s+1)*(s*t+1)
    assert dL>=0 and dP>=0
    assert len(missing)==P*dL==L*dP
    assert bool(missing)==bool(dL)==bool(dP)
    return P,L,N,dL,dP,len(missing)


class TestProjectionCensus(unittest.TestCase):
    def test_all_small_girth_eight_sources(self):
        universe=list(product(range(3),range(4)))
        count=regular=0
        for mask in range(1<<len(universe)):
            flags=[a for i,a in enumerate(universe) if mask>>i&1]
            R,S=rows(flags)
            if any(forbidden(R)):
                continue
            census(flags);count+=1
            if flags and len(set(map(len,R.values())))==len(set(map(len,S.values())))==1:
                s=len(next(iter(S.values())))-1;t=len(next(iter(R.values())))-1
                regular_census(flags,s,t);regular+=1
        self.assertGreater(count,1000)
        self.assertGreater(regular,10)

    def test_original_moore_defects_and_fixed_budget(self):
        for name,b,C,ell,M in (("W32",2,0,2,100),("doubleW32",2,100,2,1000),
                                ("wenger3",1,3,1,100)):
            const=source_local_constants(b,C,ell,M)
            src,_=original_source_case(name)
            s,t=src["s"],src["t"];r=min(s,t)
            P,L,N,dL,dP,missing=regular_census(src["flags"],s,t)
            self.assertLessEqual(dL,C*r*r)
            self.assertLessEqual(P,const["source_V0"]*r**3)
            self.assertLessEqual(missing,const["source_V0"]*C*r**5)
            if name=="W32":
                self.assertEqual(missing,0)
            else:
                self.assertGreater(missing,0)

    def test_original_vs_deleted_projection(self):
        # A removed middle flag destroys availability, not existence
        # of its original projection. Keep the two ledgers distinct.
        I=[(0,0),(1,0),(1,1),(0,2),(2,1)]
        A=[a for a in I if a!=(1,0)]
        RI,SI,PI,MI=census(I)
        RA,SA,PA,MA=census(A)
        self.assertIn((0,1),PI)
        self.assertNotIn((0,1),PA)
        self.assertNotIn((0,1),MI)
        self.assertIn((0,1),MA)
        self.assertLessEqual(PA,PI)
        # Disconnected regular source: exact defect counts all cross pairs.
        flags=[(0,0),(1,1)]
        self.assertEqual(regular_census(flags,0,0),(2,2,2,1,1,2))

    def test_material_girth_hypotheses(self):
        # C4: projection endpoints can be incident.
        flags=list(product(range(2),repeat=2))
        self.assertTrue(set(projections(flags))&set(flags))
        # C6: duplicate middle-flag buckets.
        flags=[(0,0),(1,0),(1,1),(2,1),(2,2),(0,2)]
        self.assertEqual(forbidden(rows(flags)[0]),(False,True))
        self.assertEqual(len(projections(flags)[0,1]),2)
        self.assertGreater(sum(map(len,projections(flags).values())),len(projections(flags)))


if __name__=="__main__":
    unittest.main()
