"""Independent ID oracle, complete rank-two transition classes and budget gates."""
import itertools
import random
import unittest
from collections import Counter
from copy import deepcopy
from math import comb

from app_gio02b1_factorized import CountRow
from app_gio02c1b_fused import LazyFusedCountDelta
from app_gio02c2c_weighted import WeightedTriangleDelta,WeightedBudget,_common_affected
from test_app_gio02b2_components import literal_rows
from test_app_gio02b1_factorized import final_state


CAPS=("probes","pairs","coefficients","terms")


def raw(e):
    return e.snapshot(),dict(e._groups),deepcopy(e._coords)


def assert_index(test,e):
    groups=Counter(tuple(sorted(g)) for g in e.snapshot()[0].values())
    coords={}
    for u,v in groups:
        coords.setdefault(u,set()).add(v)
        coords.setdefault(v,set()).add(u)
    test.assertEqual(e._groups,groups)
    test.assertEqual(e._coords,coords)


class WeightedTests(unittest.TestCase):
    def compare(self,e,edits,baseline=None):
        old=e.snapshot()[0]
        new=final_state(old,edits)
        r=e.apply(edits)
        self.assertEqual(r.status,"COMPLETE",r)
        self.assertEqual(r.rows,literal_rows(old,new,(3,)))
        self.assertEqual(e.snapshot(),(new,{3:r.rows[0].after}))
        assert_index(self,e)
        if baseline is not None:
            b=baseline.apply(edits)
            self.assertEqual(b.status,"COMPLETE",b)
            self.assertEqual(r.rows,b.rows)
            self.assertEqual(e.snapshot(),baseline.snapshot())
        w=r.work
        self.assertLessEqual(w.touched,2*w.changed)
        self.assertLessEqual(w.phase_edges,2*w.changed)
        self.assertEqual(w.pairs,comb(w.move_cells+1,2))
        self.assertLessEqual(w.coefficients,2*w.phase_edges+w.pairs)
        self.assertLessEqual(w.terms,w.probes+w.pairs)
        return r

    def test_exhaustive_transitions(self):
        opts=(None,(0,1),(0,2),(1,2))
        states=list(itertools.product(opts,repeat=3))
        for old in states:
            for new in states:
                e=WeightedTriangleDelta()
                b=LazyFusedCountDelta((3,),max_rank=2)
                self.compare(e,dict(enumerate(old)),b)
                self.compare(e,dict(enumerate(new)),b)

    def test_seeded_arbitrary_ids_and_support_replacements(self):
        rng=random.Random(20261213)
        e=WeightedTriangleDelta()
        b=LazyFusedCountDelta((3,),max_rank=2)
        opts=[None]+list(itertools.combinations(range(6),2))
        ids=[0,1,2,3,4,5,6,7,8,2**128]
        for _ in range(600):
            edits={i:rng.choice(opts) for i in rng.sample(ids,rng.randrange(7))}
            self.compare(e,edits,b)

    def test_four_classes_and_one_move_impossible(self):
        s=[(0,1)]*3
        t=[(0,1),(0,2),(1,2)]
        u=[(4,5),(4,6),(5,6)]
        for old,new in ((s,[(4,5)]*3),(s,u),(t,[(4,5)]*3),(t,u),
                        (s,t),(t,s),(t,[t[0],t[2],t[1]])):
            e=WeightedTriangleDelta()
            self.compare(e,dict(enumerate(old)))
            r=self.compare(e,dict(enumerate(new)))
            self.assertEqual(r.rows,(CountRow(3,1,1,0,0,1),))
        # Two unchanged supports determine the third uniquely.
        for old in (s,t):
            e=WeightedTriangleDelta()
            self.compare(e,dict(enumerate(old)))
            r=self.compare(e,{0:(8,9)})
            self.assertEqual(r.rows[0].preserved,0)
        # Repeated moves in one cell; distinct owner IDs, not cell IDs.
        e=WeightedTriangleDelta()
        self.compare(e,{i:(0,1) for i in range(6)})
        r=self.compare(e,{0:(4,5),1:(4,5),2:(4,5)})
        self.assertEqual(r.rows,(CountRow(3,20,2,0,18,2),))

    def test_common_kernel_large_exact_integer_and_permanent(self):
        a,b,c=(0,1),(0,2),(1,2)
        x,y,z=(4,5),(4,6),(5,6)
        old,new=(a,b,c),(x,y,z)
        weights=((2,0,1),(1,3,0),(0,1,2))
        moves={(g,h):weights[i][j] for i,g in enumerate(old)
               for j,h in enumerate(new) if weights[i][j]}
        # A matrix can also contribute old single/new single motifs.
        # Literal ID oracle independently verifies all four classes.
        state0,state1={},{}
        for (g,h),n in moves.items():
            for _ in range(n):
                i=len(state0)
                state0[i]=frozenset(g)
                state1[i]=frozenset(h)
        expected=literal_rows(state0,state1,(3,))[0].preserved
        self.assertEqual(_common_affected(moves,lambda _:0,lambda _:None),expected)
        # Synthetic capacities, not allocated owners, check integer arithmetic.
        n=10**9
        self.assertEqual(_common_affected({(a,x):n,(b,y):n,(c,z):n},
                         lambda _:0,lambda _:None),3*comb(n,3)+n**3)
        self.assertGreater(n**3,2**64)
        # Exactly two moves plus one unchanged diagonal completion.
        self.assertEqual(_common_affected({(b,c):n,(c,b):n},
                         lambda e:n if e==a else 0,lambda _:None),
                         2*comb(n,3)+n**3)

    def test_budget_refusal_retry_and_invalid(self):
        seed={0:(0,1),1:(0,2),2:(1,2),3:(0,1),4:(0,1),5:(5,6)}
        edits={0:(0,1),1:(1,2),2:(0,2),3:(4,5),4:None,6:(0,2)}
        a,b=WeightedTriangleDelta(),WeightedTriangleDelta()
        self.assertEqual(a.apply(seed),b.apply(seed))
        complete=b.apply(edits)
        saved=raw(a)
        caps={key:getattr(complete.work,key) for key in CAPS}
        self.assertTrue(all(caps.values()))
        for key,value in caps.items():
            for cap in {0,value-1}:
                r=a.apply(edits,WeightedBudget(**{key:cap}))
                self.assertEqual((r.status,r.reason,r.rows),("UNKNOWN",key,None))
                self.assertEqual(getattr(r.work,key),cap)
                self.assertEqual(raw(a),saved)
        self.assertEqual(a.apply(edits,WeightedBudget(**caps)),complete)
        self.assertEqual(raw(a),raw(b))
        self.assertEqual(a.apply({0:(0,1)},WeightedBudget(**dict.fromkeys(CAPS,0))).status,
                         "COMPLETE")
        saved=raw(a)
        for bad in ({0:(0,)},{0:(1,1)},{0:(0,1,2)},{False:(0,1)},{0:(-1,2)}):
            with self.assertRaises(ValueError):
                a.apply(bad)
            self.assertEqual(raw(a),saved)
        with self.assertRaises(ValueError):
            a.apply({},object())
        with self.assertRaises(ValueError):
            WeightedBudget(pairs=-1)

    def test_large_multiplicity_and_background_locality(self):
        e=WeightedTriangleDelta()
        n=4000
        edges=((0,1),(0,2),(1,2))
        for start in range(0,3*n,64):
            r=e.apply({i:edges[i//n] for i in range(start,min(3*n,start+64))})
            self.assertEqual(r.status,"COMPLETE")
        self.assertEqual(e.counts()[3],3*comb(n,3)+n**3)
        r=e.apply({0:(0,2)})
        self.assertEqual(r.rows[0].preserved,3*comb(n,3)+n**3-comb(n-1,2)-n*n)
        self.assertEqual(r.work.pairs,1)
        assert_index(self,e)

        def run(background):
            a=WeightedTriangleDelta()
            for start in range(0,background,64):
                a.apply({1000+i:(100+2*i,101+2*i)
                         for i in range(start,min(background,start+64))})
            self.compare(a,{0:(0,1),1:(0,2),2:(1,2)},None) if not background else a.apply(
                {0:(0,1),1:(0,2),2:(1,2)})
            r=a.apply({1:(1,2),2:(0,2)})
            self.assertEqual(r.rows,(CountRow(3,1,1,0,0,1),))
            return r.work
        self.assertEqual(run(0),run(2048))

    def test_star_above_generic_ball_cap(self):
        e=WeightedTriangleDelta()
        self.assertEqual(e.apply({v:(0,v) for v in range(1,49)}).status,"COMPLETE")
        self.assertEqual(e.apply({v:(0,v) for v in range(49,81)}).status,"COMPLETE")
        r=e.apply({81:(1,2)})
        self.assertEqual(r.rows,(CountRow(3,0,1,1,0,0),))
        self.assertLessEqual(r.work.probes,2)
        assert_index(self,e)


if __name__=="__main__":
    unittest.main()
