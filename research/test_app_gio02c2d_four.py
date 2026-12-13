"""Independent literal oracle and all K4 completion/transaction boundaries."""
import itertools
import random
import unittest
from collections import Counter
from copy import deepcopy
from math import comb

from app_gio02c2d_four import WeightedFourDelta,FourBudget,_complete4,_common4
from app_gio02c1b_fused import LazyFusedCountDelta
from app_gio02b1_factorized import CountRow
from test_app_gio02b2_components import literal_rows
from test_app_gio02b1_factorized import final_state
from test_app_gio02c2c_weighted import assert_index


CAPS=("probes","pairs","triples","completions","coefficients","terms")


def qualifies(edges):
    deg=Counter(v for e in edges for v in e)
    if min(deg.values())<2:
        return False
    seen={0}
    while True:
        expanded=seen|{i for i,e in enumerate(edges)
                      if any(set(e)&set(edges[j]) for j in seen)}
        if expanded==seen:
            return len(seen)==4
        seen=expanded


def raw(e):
    return e.snapshot(),dict(e._groups),deepcopy(e._coords)


class FourTests(unittest.TestCase):
    def compare(self,e,edits,baseline=None):
        old=e.snapshot()[0]
        new=final_state(old,edits)
        r=e.apply(edits)
        self.assertEqual(r.status,"COMPLETE",r)
        self.assertEqual(r.rows,literal_rows(old,new,(4,)))
        self.assertEqual(e.snapshot(),(new,{4:r.rows[0].after}))
        assert_index(self,e)
        if baseline is not None:
            b=baseline.apply(edits)
            self.assertEqual(b.status,"COMPLETE",b)
            self.assertEqual(r.rows,b.rows)
        w=r.work
        self.assertLessEqual(w.touched,2*w.changed)
        self.assertLessEqual(w.phase_edges,2*w.changed)
        self.assertEqual(w.pairs,comb(w.move_cells+1,2))
        self.assertEqual(w.triples,comb(w.move_cells+2,3))
        return r

    def test_completion_exhaustive(self):
        edges=list(itertools.combinations(range(6),2))
        candidates=list(itertools.combinations(range(7),2))
        for triple in itertools.combinations_with_replacement(edges,3):
            expected={e for e in candidates if qualifies(triple+(e,))}
            got=_complete4(*triple,lambda _:None)
            self.assertEqual(set(got),expected,triple)
            self.assertEqual(len(got),len(set(got)))
            self.assertLessEqual(len(got),3)

    def test_exhaustive_four_owner_transitions(self):
        opts=(None,(0,1),(0,2),(1,2))
        states=list(itertools.product(opts,repeat=4))
        for old in states:
            for new in states:
                e=WeightedFourDelta()
                self.compare(e,dict(enumerate(old)))
                self.compare(e,dict(enumerate(new)))

    def test_random_differential(self):
        rng=random.Random(20261213)
        e=WeightedFourDelta()
        b=LazyFusedCountDelta((4,),max_rank=2)
        opts=[None]+list(itertools.combinations(range(6),2))
        ids=list(range(10))+[2**128]
        for _ in range(600):
            edits={i:rng.choice(opts) for i in rng.sample(ids,rng.randrange(7))}
            self.compare(e,edits,b)

    def test_four_classes_and_one_to_four_moves(self):
        single=[(0,1)]*4
        wedge=[(0,1),(0,1),(1,2),(1,2)]
        triangle=[(0,1),(0,1),(0,2),(1,2)]
        cycle=[(0,1),(1,2),(2,3),(0,3)]
        for old in (single,wedge,triangle,cycle):
            for target in (single,wedge,triangle,cycle):
                for shift in (0,10):
                    new=[tuple(v+shift for v in e) for e in target]
                    e=WeightedFourDelta()
                    self.compare(e,dict(enumerate(old)))
                    r=self.compare(e,dict(enumerate(new)))
                    self.assertEqual(r.rows,(CountRow(4,1,1,0,0,1),))
        e=WeightedFourDelta()
        self.compare(e,dict(enumerate(triangle)))
        # Exactly one moved ID, unchanged triangle.
        r=self.compare(e,{0:(0,2)})
        self.assertEqual(r.rows,(CountRow(4,1,1,0,0,1),))
        # One move with repeated unchanged opposite side.
        e=WeightedFourDelta()
        self.compare(e,{0:(0,1),1:(0,1),2:(1,2),3:(1,2)})
        self.assertEqual(self.compare(e,{0:(0,2)}).rows,
                         (CountRow(4,1,1,0,0,1),))
        # Two moved disjoint supports swapped; remaining edges join them.
        e=WeightedFourDelta()
        self.compare(e,dict(enumerate(cycle)))
        self.assertEqual(self.compare(e,{0:cycle[2],2:cycle[0]}).rows[0].preserved,1)
        # Three moved IDs and exactly one unchanged.
        e=WeightedFourDelta()
        self.compare(e,dict(enumerate(triangle)))
        self.assertEqual(self.compare(e,{0:(0,2),2:(1,2),3:(0,1)}).rows[0].preserved,1)

    def test_large_exact_weights(self):
        n=10**9
        g,h=(0,1),(4,5)
        self.assertEqual(_common4({(g,h):n},lambda _:0,lambda _:(),lambda _:None),
                         comb(n,4))
        self.assertGreater(comb(n,4),2**64)
        e=WeightedFourDelta()
        for start in range(0,10000,64):
            r=e.apply({i:g for i in range(start,min(10000,start+64))})
            self.assertEqual(r.status,"COMPLETE")
        self.assertEqual(e.counts()[4],comb(10000,4))
        r=e.apply({i:h for i in range(4)})
        self.assertEqual(r.rows[0].preserved,comb(9996,4)+1)
        self.assertEqual(r.rows[0].created,0)
        assert_index(self,e)

    def test_caps_and_atomic_retry(self):
        seed={0:(0,1),1:(0,1),2:(0,2),3:(1,2),4:(1,2),
              5:(0,3),6:(2,3),7:(0,1)}
        edits={0:(0,2),2:(1,2),3:(0,1),4:(0,3),6:None,8:(2,3)}
        a,b=WeightedFourDelta(),WeightedFourDelta()
        self.assertEqual(a.apply(seed),b.apply(seed))
        complete=b.apply(edits)
        self.assertEqual(complete.status,"COMPLETE")
        saved=raw(a)
        caps={key:getattr(complete.work,key) for key in CAPS}
        self.assertTrue(all(caps.values()),caps)
        for key,value in caps.items():
            for cap in {0,value-1}:
                r=a.apply(edits,FourBudget(**{key:cap}))
                self.assertEqual((r.status,r.reason,r.rows),("UNKNOWN",key,None))
                self.assertEqual(getattr(r.work,key),cap)
                self.assertEqual(raw(a),saved)
        self.assertEqual(a.apply(edits,FourBudget(**caps)),complete)
        self.assertEqual(raw(a),raw(b))
        self.assertEqual(a.apply({},FourBudget(**dict.fromkeys(CAPS,0))).status,"COMPLETE")
        saved=raw(a)
        for bad in ({0:(0,)},{0:(1,1)},{0:(0,1,2)},{False:(0,1)},{0:(-1,2)}):
            with self.assertRaises(ValueError):
                a.apply(bad)
            self.assertEqual(raw(a),saved)
        with self.assertRaises(ValueError):
            FourBudget(triples=-1)

    def test_star_and_background_locality(self):
        e=WeightedFourDelta()
        for start in (1,49):
            self.assertEqual(e.apply({v:(0,v) for v in range(start,min(start+48,81))}).status,
                             "COMPLETE")
        self.assertEqual(e.counts()[4],0)
        r=e.apply({81:(1,81),82:(2,81)})
        self.assertEqual(r.rows,(CountRow(4,0,1,1,0,0),))
        assert_index(self,e)
        def run(background):
            a=WeightedFourDelta()
            for start in range(0,background,64):
                a.apply({1000+i:(100+2*i,101+2*i)
                         for i in range(start,min(background,start+64))})
            a.apply({0:(0,1),1:(1,2),2:(2,3),3:(0,3)})
            r=a.apply({0:(2,3),2:(0,1)})
            self.assertEqual(r.rows,(CountRow(4,1,1,0,0,1),))
            return r.work
        self.assertEqual(run(0),run(2048))


if __name__=="__main__":
    unittest.main()
