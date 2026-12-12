"""Independent allocation and ID-set oracles for the dispatch decisions."""
import itertools
import random
import unittest
from collections import Counter

from app_gio02b1_factorized import FactorizedCountDelta, CountRow
from app_gio02b4_neighborhoods import NeighborhoodCountDelta
from app_gio02b5_occupancy import OccupancyCountDelta
from app_gio02c1_adaptive import AdaptiveCountDelta, AdaptiveBudget, _adaptive_count
from test_app_gio02b3_sparse_vectors import reference
from test_app_gio02b2_components import internal, literal_rows
from test_app_gio02b1_factorized import final_state


UNIT=((0,1),(0,2),(0,3),(0,1,2),(0,2,3),(0,1,3))
FIELDS=("postings","vectors","branches","cells","coefficients","types","probes",
        "occupancies","incidences","convolutions","dispatch",
        "direct_blocks","sparse_blocks","occupancy_blocks","ball_types")


class AdaptiveTests(unittest.TestCase):
    def direct(self,cells,sizes,common):
        work=Counter()
        got=_adaptive_count(cells,sizes,lambda k:work.update((k,)),common)
        expected,_=reference(cells,sizes,common)
        self.assertEqual(got,expected)
        self.assertEqual(sum(work[k] for k in
            ("direct_blocks","sparse_blocks","occupancy_blocks")),1)
        return got,work

    def test_isolated_both_views_and_empty(self):
        # Root adjacent only in old view, so a common selection uses
        # only the root; with common=False the other cell is eligible.
        cells=[((0,1),(7,8),4,2),((1,2),(9,10),3,3)]
        got,w=self.direct(cells,(2,4,6),True)
        self.assertEqual(got,{2:5,4:1,6:0})
        self.assertEqual(w["direct_blocks"],1)
        self.assertEqual(self.direct(cells,(2,4,6),False)[1]["occupancy_blocks"],1)
        cells=[((0,1),(7,8),4,2),((2,3),(8,9),3,3)]
        self.assertEqual(self.direct(cells,(2,4,6),True)[1]["direct_blocks"],1)
        self.direct([((0,),(0,),0,0)],(2,),False)
        self.direct([((0,),(0,),2,2)],(2,),False)
        self.direct([((0,),(0,),1,0)],(2,),False)

    def test_sparse_clique_threshold_and_negative_control(self):
        cells=[(g,g,1,0 if i==0 else 1) for i,g in enumerate(UNIT)]
        got,w=self.direct(cells,(6,),False)
        self.assertEqual(got,{6:1})
        self.assertEqual((w["sparse_blocks"],w["vectors"]),(1,1))
        self.assertEqual(w["occupancies"],0)
        self.assertEqual(self.direct(cells,(2,4,6),False)[1]["occupancy_blocks"],1)
        # Both views separately; disconnected new graph must not be
        # interpreted as qualifying merely because old is a clique.
        cells=[(g,(i+10,),1,0 if i==0 else 1) for i,g in enumerate(UNIT)]
        got,w=self.direct(cells,(6,),True)
        self.assertEqual(got,{6:0})
        self.assertEqual(w["direct_blocks"],1)
        cells=[(g,UNIT[-i-1],1,0 if i==0 else 1) for i,g in enumerate(UNIT)]
        self.assertEqual(self.direct(cells,(6,),True)[1]["sparse_blocks"],1)

    def test_exhaustive_four_cells(self):
        types=((0,1),(1,2))
        keys=list(itertools.product(types,repeat=2))
        for root in range(4):
            for n,u in ((1,0),(2,0),(2,1),(3,2)):
                for rest in itertools.product(range(3),repeat=3):
                    it=iter(rest)
                    cells=[]
                    for i,key in enumerate(keys):
                        if i==root:
                            cells.append((*key,n,u))
                        else:
                            m=next(it)
                            cells.append((*key,m,m))
                    self.direct(cells,(2,3,4,5,6),True)

    def compare(self,a,b,edits,literal=True):
        old=b.snapshot()[0] if literal else None
        x,y=a.apply(edits),b.apply(edits)
        self.assertEqual(x.status,y.status)
        self.assertEqual(x.status,"COMPLETE",(x,y))
        self.assertEqual(x.rows,y.rows)
        if literal:
            self.assertEqual(y.rows,literal_rows(old,final_state(old,edits),b.sizes))
        self.assertEqual(internal(a),internal(b))
        for key in ("changed","old_balls","new_balls","move_anchors",
                    "peak_ball","types","probes","postings"):
            self.assertEqual(getattr(x.work,key),getattr(y.work,key))
        w=y.work
        self.assertEqual(w.direct_blocks+w.sparse_blocks+w.occupancy_blocks,
                         w.old_balls+w.new_balls+w.move_anchors)
        return y

    def test_exhaustive_small_and_seeded(self):
        states=list(itertools.product((None,(0,),(0,1),(1,2)),repeat=3))
        for seed in states:
            for target in states:
                a=OccupancyCountDelta((2,3,4,6))
                b=AdaptiveCountDelta(a.sizes)
                self.compare(a,b,dict(enumerate(seed)))
                self.compare(a,b,dict(enumerate(target)))
        rng=random.Random(20261212)
        a=OccupancyCountDelta((2,3,4,5,6))
        b=AdaptiveCountDelta(a.sizes)
        opts=(None,(0,),(1,),(0,1),(1,2),(2,3),(3,4),(7,),(7,8))
        for _ in range(500):
            edits={i:rng.choice(opts) for i in rng.sample(range(9),rng.randrange(5))}
            self.compare(a,b,edits)

    def test_every_live_cap_refusal_and_exact_retry(self):
        # Cover each strategy, including a transaction where old and
        # new blocks use different kernels. No fresh budget per block.
        covered=set()
        fixtures=[
            ((2,4,6),{0:[0,1],1:[0,1],2:[1,2],3:[1,2]},
             {0:[1,2],2:[0,1],4:[0,1],5:[9]}),
            ((6,),dict(enumerate(UNIT[:-1])),{5:UNIT[-1]}),
            ((2,4,6),{0:[0],1:[0],2:[1],3:[1]},{0:[1],2:[0]}),
        ]
        for sizes,seed,edits in fixtures:
            a=AdaptiveCountDelta(sizes)
            b=AdaptiveCountDelta(sizes)
            self.assertEqual(a.apply(seed),b.apply(seed))
            complete=b.apply(edits)
            self.assertEqual(complete.status,"COMPLETE")
            saved=internal(a)
            caps={}
            for key in FIELDS:
                name="peak_ball" if key=="ball_types" else key
                value=getattr(complete.work,name)
                caps[key]=value
                if not value:
                    continue
                covered.add(key)
                for cap in {0,value-1}:
                    r=a.apply(edits,AdaptiveBudget(**{key:cap}))
                    self.assertEqual((r.status,r.reason),("UNKNOWN",key))
                    self.assertEqual(getattr(r.work,name),cap)
                    self.assertIsNone(r.rows)
                    self.assertEqual(internal(a),saved)
            self.assertEqual(a.apply(edits,AdaptiveBudget(**caps)),complete)
            self.assertEqual(internal(a),internal(b))
        self.assertEqual(covered,set(FIELDS))
        self.assertEqual(a.apply({},AdaptiveBudget(**dict.fromkeys(FIELDS,0))).status,
                         "COMPLETE")
        with self.assertRaises(ValueError):
            a.apply({0:[1,1]})
        with self.assertRaises(ValueError):
            AdaptiveBudget(dispatch=-1)

    def test_disjoint_large_exact_and_move_churn(self):
        a=FactorizedCountDelta((2,4,6))
        b=AdaptiveCountDelta(a.sizes)
        for start in range(0,20000,64):
            edits={i:[0] for i in range(start,min(20000,start+64))}
            self.assertEqual(a.apply(edits).rows,b.apply(edits).rows)
        x,y=a.apply({20000:[0]}),b.apply({20000:[0]})
        self.assertEqual(x.rows,y.rows)
        self.assertGreater(y.rows[-1].created,2**64)
        self.assertEqual((y.work.direct_blocks,y.work.sparse_blocks,y.work.occupancy_blocks),
                         (1,0,0))
        a=FactorizedCountDelta((2,))
        b=AdaptiveCountDelta(a.sizes)
        seed={0:[0],1:[0],2:[1],3:[1]}
        a.apply(seed)
        b.apply(seed)
        edits={0:[1],2:[0]}
        self.assertEqual(a.apply(edits).rows,b.apply(edits).rows)
        self.assertEqual(b.counts(),{2:2})


if __name__=="__main__":
    unittest.main()
