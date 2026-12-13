"""Independent ID oracle and factorial certificate boundary tests."""
import itertools
import random
import unittest
from math import comb

from app_gio02c2d_four import WeightedFourDelta,FourBudget
from app_gio02c2d1_pruning import (DeferredFourDelta,ZeroFourDelta,
    StrataFourDelta,PrunedFourDelta,_strata)
from test_app_gio02c2d_four import CAPS,raw
from test_app_gio02b2_components import literal_rows
from test_app_gio02b1_factorized import final_state
from test_app_gio02c2c_weighted import assert_index

VARIANTS=(DeferredFourDelta,ZeroFourDelta,StrataFourDelta,PrunedFourDelta)


class PruningTests(unittest.TestCase):
    def compare(self,engines,edits):
        old=engines[0].snapshot()[0]
        target=final_state(old,edits)
        rows=literal_rows(old,target,(4,))
        out=[e.apply(edits) for e in engines]
        for e,r in zip(engines,out):
            self.assertEqual((r.status,r.rows),("COMPLETE",rows))
            self.assertEqual(e.snapshot(),(target,{4:rows[0].after}))
            assert_index(self,e)
        self.assertEqual(out[0],out[1])
        for r in out[2:]:
            for key in CAPS:
                self.assertLessEqual(getattr(r.work,key),getattr(out[0].work,key))
        return out

    def test_population_bounds(self):
        for m,u in itertools.product(range(9),repeat=2):
            expected={sum(c) for c in itertools.combinations([1]*m+[0]*u,4)
                      if sum(c)}
            self.assertEqual(set(_strata(m,u)),expected)
        self.assertEqual(_strata(4,0),(4,))
        self.assertEqual(_strata(1,3),(1,))
        self.assertEqual(_strata(3,1),(3,))
        self.assertEqual(_strata(2,2),(2,))

    def test_exhaustive_and_random(self):
        opts=(None,(0,1),(0,2),(1,2))
        states=list(itertools.product(opts,repeat=3))
        for old in states:
            for new in states:
                engines=[cls() for cls in (WeightedFourDelta,)+VARIANTS]
                self.compare(engines,{3:(0,1),**dict(enumerate(old))})
                self.compare(engines,dict(enumerate(new)))
        rng=random.Random(20261213)
        opts=[None]+list(itertools.combinations(range(6),2))
        ids=list(range(10))+[2**128]
        engines=[cls() for cls in (WeightedFourDelta,)+VARIANTS]
        for _ in range(600):
            self.compare(engines,{i:rng.choice(opts) for i in
                         rng.sample(ids,rng.randrange(7))})

    def test_zero_on_either_phase_and_nonzero_global_count(self):
        engines=[cls() for cls in (WeightedFourDelta,)+VARIANTS]
        g=(0,1)
        seed={i:g for i in range(4)}
        seed.update({i:(100,101) for i in range(4,8)})
        self.compare(engines,seed)
        # One unaffected motif remains; old affected count positive,
        # new affected count zero. Reverse gives the opposite.
        star={i:(10,11+i) for i in range(4)}
        for edits in (star,{i:g for i in range(4)}):
            r=self.compare(engines,edits)
            self.assertEqual(r[0].rows[0].preserved,1)
            self.assertGreater(r[0].work.triples,0)
            for x in (r[2],r[4]):
                self.assertEqual((x.work.pairs,x.work.triples,x.work.completions),(0,0,0))
        # Equal totals and preserved common identity are NOT zero gates.
        e=[cls() for cls in (WeightedFourDelta,)+VARIANTS]
        self.compare(e,{0:(0,1),1:(0,1),2:(0,2),3:(1,2)})
        r=self.compare(e,{0:(0,2)})
        self.assertEqual(r[-1].rows[0].preserved,1)
        self.assertGreater(r[2].work.triples,0)
        self.assertEqual(r[-1].work.triples,0)
        self.assertEqual(r[-1].work.pairs,0)

    def test_diagonal_after_arrivals_is_not_final_population(self):
        # Inserted IDs are not common. Departures from a support can
        # be exactly compensated by arrivals without preserving identity.
        engines=[cls() for cls in (WeightedFourDelta,)+VARIANTS]
        self.compare(engines,{0:(0,1),1:(0,1),2:(0,2),3:(1,2)})
        r=self.compare(engines,{0:(0,2),1:None,4:(0,1)})
        self.assertEqual(r[-1].rows[0].preserved,0)
        self.assertEqual(r[-1].rows[0].created,1)
        # Repeated cells and all moves, no unchanged owners.
        self.compare(engines,{0:(4,5),2:(4,5),3:(4,5),4:(4,5)})
        r=self.compare(engines,{i:(8,9) for i in (0,2,3,4)})
        self.assertEqual(r[-1].rows[0].preserved,1)
        self.assertEqual(r[-1].work.pairs,0)
        self.assertGreater(r[-1].work.triples,0)

    def test_negative_64_cells_and_exact_zero_budget(self):
        old={i:(0,i+1) for i in range(64)}
        new={i:(100,101+i) for i in range(64)}
        e=PrunedFourDelta()
        self.assertEqual(e.apply(old).status,"COMPLETE")
        r=e.apply(new,FourBudget(pairs=0,triples=0,completions=0))
        self.assertEqual(r.status,"COMPLETE",r)
        self.assertEqual(r.rows[0].after,0)
        self.assertEqual((r.work.pairs,r.work.triples,r.work.completions),(0,0,0))
        assert_index(self,e)
        # A nonzero phase control cannot falsely accept a zero common cap.
        e=PrunedFourDelta()
        e.apply({i:(0,1) for i in range(4)})
        saved=raw(e)
        r=e.apply({i:(4,5) for i in range(4)},FourBudget(triples=0))
        self.assertEqual((r.status,r.reason,r.rows),("UNKNOWN","triples",None))
        self.assertEqual(raw(e),saved)

    def test_all_live_caps_retry(self):
        seed={0:(0,1),1:(0,1),2:(0,2),3:(1,2),4:(1,2),
              5:(0,3),6:(2,3),7:(0,1),9:(1,2),10:(0,2)}
        edits={0:(0,2),2:(1,2),3:(0,1),4:(0,3),6:None,8:(2,3)}
        for cls in VARIANTS:
            a,b=cls(),cls()
            self.assertEqual(a.apply(seed),b.apply(seed))
            complete=b.apply(edits)
            self.assertEqual(complete.status,"COMPLETE")
            saved=raw(a)
            caps={key:getattr(complete.work,key) for key in CAPS}
            self.assertTrue(all(caps.values()),(cls,caps))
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
            with self.assertRaises(ValueError):
                a.apply({0:(0,)})
            self.assertEqual(raw(a),saved)


if __name__=="__main__":
    unittest.main()
