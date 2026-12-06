"""F17-C5: exact original flag counting and source/alphabet envelopes."""
from itertools import product
from fractions import Fraction as F
import unittest
from gio_t3d4_few_outliers import original_source_case
from gio_t3d7_local_psd_rowtop import minimal_pair_alphabet, source_local_constants
from test_gio_t3f17c2_incidence_kernel import rows


def choose2(a):
    return a*(a-1)//2


def envelopes(P,L,N,s,t,b,C,r,aP,aL):
    assert N==(t+1)*P==(s+1)*L
    assert 1<=r<=min(s,t) and max(s,t)<=b*r
    assert 0<=L-(t+1)*(s*t+1)<=C*r*r
    for V,a in ((P,aP),(L,aL)):
        assert a>=2 and choose2(a-1)<V<=choose2(a)
    c=source_local_constants(b,C,0,0)
    v0=c["source_V0"];n0=c["source_N0"];a0=c["alphabet_a0"]
    assert P<=v0*r**3 and L<=v0*r**3
    assert r**4<=N<=n0*r**4
    assert aP*aP<=a0*a0*r**3 and aL*aL<=a0*a0*r**3
    assert aP*aL<=a0*a0*r**3


class TestSourceEnvelopes(unittest.TestCase):
    def test_literal_original_flags_and_minimal_alphabets(self):
        for name in ("W32","W33","doubleW32","dualQminus42","wenger3","wenger5"):
            src,maps=original_source_case(name)
            s,t=src["s"],src["t"];r=min(s,t)
            R,S=rows(src["flags"])
            flags=set(src["flags"])
            self.assertEqual(len(flags),len(src["flags"]))
            for p,ls in R.items():
                self.assertEqual(len(ls),len({(q,l) for q,l in flags if q==p}))
                self.assertEqual(len(ls),t+1)
            for l,ps in S.items():
                self.assertEqual(len(ps),len({(p,m) for p,m in flags if m==l}))
                self.assertEqual(len(ps),s+1)
            P,L,N=len(R),len(S),len(flags)
            aP=minimal_pair_alphabet(P);aL=minimal_pair_alphabet(L)
            self.assertEqual(aP,len({x for pair in maps["f"] for x in pair}))
            self.assertEqual(aL,len({x for pair in maps["g"] for x in pair}))
            delta=L-(t+1)*(s*t+1)
            b=(max(s,t)+r-1)//r;C=(delta+r*r-1)//(r*r)
            envelopes(P,L,N,s,t,b,C,r,aP,aL)

    def test_exact_scalar_boundary_ledger(self):
        count=0
        # These are scalar ledgers, not assertions of graph existence.
        for r,b,C in product((1,2,3,7,10),(1,2,4),(0,1,5)):
            for s,t in ((r,b*r),(b*r,r),(r,r)):
                for delta in {0,C*r*r,((C*r*r)//2)}:
                    L=(t+1)*(s*t+1)+delta
                    P=F((s+1)*L,t+1)
                    if P.denominator!=1:
                        continue
                    P=int(P);N=(s+1)*L
                    envelopes(P,L,N,s,t,b,C,r,minimal_pair_alphabet(P),minimal_pair_alphabet(L))
                    count+=1
        self.assertGreater(count,100)

    def test_positive_factor_cancellation(self):
        # The point-side bound is obtained by cancelling t+1, not by
        # assuming that the two typed source cardinalities coincide.
        for s,t,C,r in product((1,2,7),(1,3,9),(0,1,4),(1,2)):
            Q=s*t+1+C*r*r
            upper=(s+1)*Q
            for vp in (F(upper)-F(1,3),F(upper),F(upper)+F(1,3)):
                self.assertEqual((t+1)*vp<=(t+1)*upper,vp<=upper)
            self.assertGreater((t+1)*(F(upper)+F(1,3)),(t+1)*upper)
        # Positivity of the cancelled factor is essential.
        self.assertTrue(0*2<=0*1)
        self.assertFalse(2<=1)
        self.assertTrue((-1)*2<=(-1)*1)

    def test_predecessor_threshold_boundaries(self):
        for a in range(2,201):
            for V in {choose2(a-1)+1,choose2(a)}:
                self.assertEqual(minimal_pair_alphabet(V),a)
                self.assertLess(choose2(a-1),V)
                self.assertLessEqual(V,choose2(a))
                self.assertLessEqual((a-2)**2,2*V)
                self.assertFalse(choose2(a)<V) # a+1 fails predecessor minimality
        self.assertEqual(minimal_pair_alphabet(1),2)


if __name__=="__main__":
    unittest.main()
