"""F18-A4: full-source heavy pencil endpoint charge and exact guard."""
from itertools import product, permutations, combinations
import unittest
from gio_t3d4_few_outliers import original_source_case
from gio_t3d7_local_psd_rowtop import source_local_constants
from test_gio_t3f17c2_incidence_kernel import rows, forbidden
from test_gio_t3f18a1_pencil_moments import pencil, projections
from test_gio_t3f18a3_anchor_deletion import anchor_buckets


def heavy(flags,f,g,H):
    flags=set(flags)
    P,L=pencil(flags,f,0),pencil(flags,g,1)
    B={(q,l) for q,l in flags if any(P[l,x]>H for x in f[q])}
    D={(p,z) for p,z in flags if any(L[p,y]>H for y in g[z])}
    T=sum(c for d in (P,L) for c in d.values() if c>H)
    left,_,right=anchor_buckets(flags)
    E=set().union(*(left[a] for a in B),*(right[a] for a in D))
    return E,B,D,T,P,L


def verify(flags,f,g,H):
    E,B,D,T,P,L=heavy(flags,f,g,H)
    R,S=rows(flags)
    s=max((len(v)-1 for v in S.values()),default=0)
    t=max((len(v)-1 for v in R.values()),default=0)
    # Independent endpoint-first predicate using original projection.
    oracle={(q,z) for (q,z),mids in projections(flags).items()
            for p,l in mids if any(P[l,x]>H for x in f[q])
            or any(L[p,y]>H for y in g[z])}
    assert E==oracle
    assert E<=set(projections(flags))
    assert len(B)+len(D)<=T
    assert len(E)<=s*t*(len(B)+len(D))<=s*t*T
    moment=sum(c*c for d in (P,L) for c in d.values())
    assert (H+1)*len(E)<=s*t*moment
    return E,T


class TestHeavyEndpointCharging(unittest.TestCase):
    def test_exhaustive_small_sources(self):
        universe=list(product(range(3),repeat=2))
        labels=list(combinations(range(3),2))
        count=0
        for mask in range(1<<len(universe)):
            flags=[a for i,a in enumerate(universe) if mask>>i&1]
            if any(forbidden(rows(flags)[0])):
                continue
            for f,g in product(permutations(labels),repeat=2):
                previous=None
                for H in (0,1,2,3):
                    E,_=verify(flags,f,g,H)
                    if previous is not None:
                        self.assertLessEqual(E,previous)
                    previous=E
                count+=1
        self.assertGreater(count,10000)

    def test_fixed_source_budget_and_guard(self):
        for name,b,C,ell,M in (("W32",2,0,2,100),("doubleW32",2,100,2,1000),
                                ("wenger3",1,3,1,100)):
            const=source_local_constants(b,C,ell,M)
            for scheme in ("lex","correlated"):
                src,maps=original_source_case(name,scheme)
                flags=src["flags"];r=min(src["s"],src["t"])
                cap=b*b*(4*const["source_N0"]+2*const["original_owner_conflict_J0"])*r**6
                for H in (0,1,2,3,5,100):
                    E,T=verify(flags,maps["f"],maps["g"],H)
                    self.assertLessEqual((H+1)*len(E),cap)
                    P,L=pencil(flags,maps["f"],0),pencil(flags,maps["g"],1)
                    for (q,z),mids in projections(flags).items():
                        self.assertEqual(len(mids),1)
                        p,l=next(iter(mids))
                        good=all(P[l,x]<=H for x in maps["f"][q]) and all(L[p,y]<=H for y in maps["g"][z])
                        self.assertEqual((q,z) not in E,good)

    def test_frozen_original_occupancy_and_duplicate_charge(self):
        flags={(0,0),(1,0),(2,0),(1,1)}
        A=flags-{(2,0)}
        f=[(0,1),(0,2),(0,3)];g=[(0,1),(2,3)]
        E,T=verify(flags,f,g,2)
        EA,TA=verify(A,f,g,2)
        self.assertIn((0,1),projections(A))
        self.assertIn((0,1),E)
        self.assertNotIn((0,1),EA)
        self.assertGreater(T,TA)
        # Noninjective labels can double the symbol incidence charge.
        E,B,D,T,_,_=heavy({(0,0),(1,0),(1,1)},[(0,1)]*2,[(0,1)]*2,1)
        self.assertGreater(T,len(B)+len(D))
        self.assertLessEqual(len(E),T)


if __name__=="__main__":
    unittest.main()
