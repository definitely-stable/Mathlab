"""F18-A3: role-aware literal original anchor and physical deletion counts."""
from collections import defaultdict
from itertools import product, permutations, combinations
import unittest
from gio_t3d4_few_outliers import original_source_case
from test_gio_t3f17c2_incidence_kernel import rows, forbidden
from test_gio_t3f18a1_pencil_moments import projections


def anchor_buckets(flags):
    R,S=rows(flags)
    left={a:{(q,z) for p in S[l]-{q} for z in R[p]-{l}}
          for a in flags for q,l in (a,)}
    middle={a:set(product(S[l]-{p},R[p]-{l}))
            for a in flags for p,l in (a,)}
    right={a:{(q,z) for l in R[p]-{z} for q in S[l]-{p}}
           for a in flags for p,z in (a,)}
    return left,middle,right


def independent_roles(flags):
    roles=[defaultdict(set) for _ in range(3)]
    for (q,z),mids in projections(flags).items():
        for p,l in mids:
            for i,a in enumerate(((q,l),(p,l),(p,z))):
                roles[i][a].add((q,z))
    return roles


def physical(endpoints,f,g):
    return {((x,y),(xx,yy)) for q,z in endpoints
            for x,xx in permutations(f[q],2) for y,yy in permutations(g[z],2)}


def verify(flags,A,f,g):
    flags,A=set(flags),set(A)
    buckets=anchor_buckets(flags)
    oracle=independent_roles(flags)
    R,S=rows(flags)
    s=max((len(v)-1 for v in S.values()),default=0)
    t=max((len(v)-1 for v in R.values()),default=0)
    combined={}
    for a in flags:
        for i in range(3):
            assert buckets[i][a]==oracle[i][a]
            assert len(buckets[i][a])<=s*t
        combined[a]=set.union(*(b[a] for b in buckets))
        assert len(combined[a])<=3*s*t
        if all(len(v)==t+1 for v in R.values()) and all(len(v)==s+1 for v in S.values()):
            assert len(combined[a])==3*s*t
    lost=set(projections(flags))-set(projections(A))
    charged=set().union(*(combined[a] for a in flags-A))
    assert lost==charged
    assert len(lost)<=3*s*t*len(flags-A)
    lifted=physical(lost,f,g)
    assert len(lifted)<=4*len(lost)<=12*s*t*len(flags-A)
    return lost


class TestAnchorDeletion(unittest.TestCase):
    def test_exhaustive_small_sources_all_deletions(self):
        universe=list(product(range(3),repeat=2))
        labels=list(combinations(range(3),2))
        count=0
        for mask in range(1<<len(universe)):
            flags=[a for i,a in enumerate(universe) if mask>>i&1]
            if any(forbidden(rows(flags)[0])):
                continue
            for sub in range(1<<len(flags)):
                A=[a for i,a in enumerate(flags) if sub>>i&1]
                verify(flags,A,labels,labels);count+=1
        self.assertGreater(count,1000)

    def test_historical_fixed_source_all_three_roles(self):
        for name in ("W32","doubleW32","dualQminus42","wenger3"):
            for scheme in ("lex","correlated"):
                src,maps=original_source_case(name,scheme)
                flags=list(src["flags"])
                for A in (flags,flags[1:],flags[::2],[]):
                    verify(flags,A,maps["f"],maps["g"])
                s,t=src["s"],src["t"]
                self.assertEqual(len(verify(flags,flags[1:],maps["f"],maps["g"])),3*s*t)

    def test_coordinate_projection_and_erase_membership(self):
        # The endpoint and fixed anchor differ as pairs even though
        # the relevant coordinate agrees. Asymmetric, named factors.
        flags={(10,100),(20,100),(20,200)}
        e=(10,200)
        left,middle,right=anchor_buckets(flags)
        self.assertNotEqual(e,(10,100))
        self.assertNotEqual(e,(20,200))
        self.assertEqual(left[10,100],{e})
        self.assertEqual(middle[20,100],{e})
        self.assertEqual(right[20,200],{e})
        self.assertEqual(e[0],10)
        self.assertEqual(e[1],200)
        self.assertNotIn(e,flags)
        for mask in range(16):
            S={x for x in range(4) if mask>>x&1}
            from_erase={(x,y) for x in S for y in S-{x}}
            oracle={(x,y) for x,y in product(range(4),repeat=2)
                    if x in S and y in S and x!=y}
            self.assertEqual(from_erase,oracle)
            self.assertEqual(len(from_erase),len(S)*max(0,len(S)-1))
            self.assertTrue(all(x in S and y in S and x!=y for x,y in from_erase))
        f={10:(0,1)}
        g={200:(2,3)}
        corners=physical({e},f,g)
        self.assertEqual(corners,{((0,2),(1,3)),((0,3),(1,2)),
                                  ((1,2),(0,3)),((1,3),(0,2))})
        self.assertTrue(all(u[0]!=v[0] and u[1]!=v[1] for u,v in corners))

    def test_corner_lift_and_material_uniqueness(self):
        f=[(0,1),(0,1)];g=[(0,1),(0,1)]
        self.assertEqual(len(physical({(0,0)},f,g)),4)
        self.assertEqual(len(physical({(0,0),(1,1)},f,g)),4)
        # C6: deleting one middle flag may leave a second projection.
        flags={(0,0),(1,0),(1,1),(2,1),(2,2),(0,2)}
        A=flags-{(1,0)}
        self.assertEqual(forbidden(rows(flags)[0]),(False,True))
        self.assertIn((0,1),anchor_buckets(flags)[1][1,0])
        self.assertIn((0,1),projections(A))
        self.assertNotIn((0,1),set(projections(flags))-set(projections(A)))


if __name__=="__main__":
    unittest.main()
