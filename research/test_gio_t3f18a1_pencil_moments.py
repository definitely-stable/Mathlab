"""F18-A1: literal pencil moments, tail mass, and original projections."""
from collections import Counter, defaultdict
from itertools import product, permutations, combinations
import unittest
from gio_t3d4_few_outliers import original_source_case
from gio_t3d7_local_psd_rowtop import source_local_constants
from gio_t3c_intrinsic_defect import direct_original_owner_conflicts
from test_gio_t3f17c2_incidence_kernel import rows, forbidden
from test_gio_t3f17d_original_conflict import overlap


def pencil(flags,labels,axis):
    # Independent flag-first census; no collinearity or owner graph used.
    return Counter((a[1-axis],x) for a in flags for x in labels[a[axis]])


def projections(flags):
    R,S=rows(flags)
    out=defaultdict(set)
    for p,l in flags:
        for q,z in product(S[l]-{p},R[p]-{l}):
            out[q,z].add((p,l))
    return out


def verify(flags,f,g,H):
    R,S=rows(flags)
    P,L=pencil(flags,f,0),pencil(flags,g,1)
    SP,SL=sum(c*c for c in P.values()),sum(c*c for c in L.values())
    OP,OL=overlap(R,f),overlap(S,g)
    # Weighted overlap is valid without injective labels.
    assert SP==2*len(flags)+OP
    assert SL==2*len(flags)+OL
    J=direct_original_owner_conflicts({"flags":flags},{"f":f,"g":g})["J"]
    assert SP+SL==4*len(flags)+2*J
    tail=sum(c for d in (P,L) for c in d.values() if c>H)
    assert (H+1)*tail<=SP+SL
    return SP+SL,tail


class TestPencilMoments(unittest.TestCase):
    def test_all_small_c4_free(self):
        universe=list(product(range(3),repeat=2))
        labels=list(combinations(range(3),2));count=0
        for mask in range(1<<len(universe)):
            flags=[a for i,a in enumerate(universe) if mask>>i&1]
            R,_=rows(flags)
            c4,c6=forbidden(R)
            if c4:
                continue
            for f,g in product(permutations(labels),repeat=2):
                for H in (0,1,3):
                    verify(flags,f,g,H)
                count+=1
            buckets=projections(flags)
            self.assertFalse(set(buckets)&set(flags))
            if not c6:
                self.assertTrue(all(len(v)==1 for v in buckets.values()))
        self.assertEqual(count,12024)

    def test_original_and_partial_sources(self):
        for name,b,C,ell,M in (("W32",2,0,2,100),("doubleW32",2,100,2,1000),
                                ("wenger3",1,3,1,100)):
            const=source_local_constants(b,C,ell,M)
            for scheme in ("lex","correlated"):
                src,maps=original_source_case(name,scheme)
                r=min(src["s"],src["t"]);flags=src["flags"]
                cap=(4*const["source_N0"]+2*const["original_owner_conflict_J0"])*r**4
                for avail in (flags,flags[::2]):
                    buckets=projections(avail)
                    self.assertTrue(all(len(v)==1 for v in buckets.values()))
                    self.assertFalse(set(buckets)&set(flags))
                    for H in (0,1,2,5,100):
                        moment,tail=verify(avail,maps["f"],maps["g"],H)
                        self.assertLessEqual(moment,cap)
                        self.assertLessEqual((H+1)*tail,cap)

    def test_literal_incidence_pair_kernel(self):
        # Include inactive rows and joins, irregular degrees, and the
        # empty source. Count actual rectangular indicator products.
        universe=list(product(range(3),repeat=2))
        cases=Counter()
        for mask in range(1<<len(universe)):
            flags={a for i,a in enumerate(universe) if mask>>i&1}
            R,_=rows(flags)
            if forbidden(R)[0]:
                continue
            for q,z in product(range(4),repeat=2):
                k=sum(int((q,l) in flags)*int((z,l) in flags) for l in range(4))
                common=any((q,l) in flags and (z,l) in flags for l in range(4))
                expected=(sum((q,l) in flags for l in range(4)) if q==z else 0)+int(q!=z and common)
                self.assertEqual(k,expected)
                cases["diagonal" if q==z else "shared" if common else "disjoint"]+=1
        self.assertEqual(sum(cases.values()),334*16)
        self.assertTrue(all(cases[k]>0 for k in ("diagonal","shared","disjoint")))
        # Without C4-free, off-diagonal entry can exceed the indicator.
        flags=set(product(range(2),repeat=2))
        self.assertEqual(sum((0,l) in flags and (1,l) in flags for l in range(2)),2)

    def test_material_hypotheses_and_threshold(self):
        flags=list(product(range(2),repeat=2));f=g=[(0,1),(0,2)]
        R,S=rows(flags)
        P=pencil(flags,f,0)
        self.assertGreater(sum(c*c for c in P.values()),2*len(flags)+overlap(R,f))
        # A C6, with no C4, gives two actual length-three projections
        # of the same nonincident endpoint.
        flags=[(0,0),(1,0),(1,1),(2,1),(2,2),(0,2)]
        R,_=rows(flags)
        self.assertEqual(forbidden(R),(False,True))
        self.assertEqual(len(projections(flags)[0,1]),2)
        # Equality at H+1 and strict threshold H.
        for H in range(10):
            c=H+1
            self.assertEqual((H+1)*c,c*c)
            self.assertEqual(sum(v for v in (H,H+1) if v>H),H+1)


if __name__=="__main__":
    unittest.main()
