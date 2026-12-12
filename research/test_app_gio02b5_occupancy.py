"""Independent cell allocations, explicit ID sets and atomic budget tests."""
import itertools
import random
import unittest
from collections import Counter
from math import comb

from app_gio02b4_neighborhoods import NeighborhoodCountDelta
from app_gio02b5_occupancy import OccupancyBudget, OccupancyCountDelta, _connected_occupancies
from test_app_gio02b3_sparse_vectors import reference
from test_app_gio02b2_components import internal, literal_rows
from test_app_gio02b1_factorized import final_state


def connected(supports):
    reached={0}
    while True:
        extra={i for i,g in enumerate(supports)
               if any(set(g)&set(supports[j]) for j in reached)}
        if extra<=reached:
            return len(reached)==len(supports)
        reached |= extra


class OccupancyTests(unittest.TestCase):
    def direct(self,cells,sizes,common):
        work=Counter()
        got=_connected_occupancies(cells,sizes,lambda k:work.update((k,)),common)
        expected,_=reference(cells,sizes,common)
        self.assertEqual(got,expected)
        active=[i for i,(_,_,n,u) in enumerate(cells) if n>u]
        live=[i for i,(_,_,n,u) in enumerate(cells) if n]
        count=0
        if active:
            for t in range(1,min(max(sizes),len(live))+1):
                for ids in itertools.combinations(live,t):
                    if active[0] in ids and connected([cells[i][0] for i in ids]):
                        count+=1
        self.assertEqual(work["occupancies"],count)
        self.assertEqual(work["branches"],count-bool(active))
        self.assertEqual(work["vectors"],0)
        return got,work

    def test_exhaustive_unique_active_cell(self):
        types=((0,1),(1,2))
        keys=list(itertools.product(types,repeat=2))
        for root in range(4):
            for n,u in ((1,0),(2,0),(2,1),(3,2)):
                for other in itertools.product(range(3),repeat=3):
                    it=iter(other)
                    cells=[]
                    for i,key in enumerate(keys):
                        cap=(n,u) if i==root else (lambda x:(x,x))(next(it))
                        cells.append((*key,*cap))
                    self.direct(cells,(2,3,4,5,6),True)
        self.direct([(types[0],types[0],2,2)],(2,4,6),False)
        self.direct([(types[0],types[0],0,0)],(2,4,6),False)

    def test_joint_graphs_need_not_share_connected_edges(self):
        # Old edges 0-1,1-2; new edges 0-1,0-2. Both connected, but
        # intersection of edge sets disconnected. All three cells can
        # participate in a six-owner motif with two owners each.
        cells=[((0,1),(1,2),2,0),((1,2),(0,1),2,2),
               ((2,3),(2,3),2,2)]
        got,_=self.direct(cells,(2,4,6),True)
        self.assertEqual(got[6],1)

    def test_projection_twins_and_private_coverage(self):
        # Equal old support in two DIFFERENT cells already supplies
        # two owners in that projection, so no per-cell >=2 condition.
        cells=[((0,1),(3,4),1,0),((0,1),(4,5),1,1),
               ((0,1),(3,5),1,1)]
        got,_=self.direct(cells,(2,3,4),True)
        self.assertEqual(got[3],1)
        # A partial occupied set can have a private coordinate that
        # ceases to be private when further cells are added.
        cells=[((0,1),(0,1),1,0),((1,2),(1,2),1,1),
               ((0,2),(0,2),1,1)]
        got,_=self.direct(cells,(2,3),False)
        self.assertEqual(got,{2:0,3:1})

    def test_dense_binomial_polynomial(self):
        cells=[((0,1),(0,1),10001,10000),
               ((1,2),(1,2),10000,10000)]
        # Separate closed form: root anchor is the one new owner.
        expected=comb(10000,5)+sum(comb(10000,i-1)*comb(10000,6-i)
                                   for i in range(2,5))
        work=Counter()
        got=_connected_occupancies(cells,(2,4,6),lambda k:work.update((k,)))
        self.assertEqual(got[6],expected)
        self.assertEqual(got[6],21656668249900002000)
        self.assertEqual(work["occupancies"],2)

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
        self.assertEqual(y.work.vectors,0)
        return x,y

    def test_exhaustive_transactions_and_random(self):
        states=list(itertools.product((None,(0,),(0,1),(1,2)),repeat=3))
        for seed in states:
            for target in states:
                a=NeighborhoodCountDelta((2,3,4,6))
                b=OccupancyCountDelta(a.sizes)
                self.compare(a,b,dict(enumerate(seed)))
                self.compare(a,b,dict(enumerate(target)))
        rng=random.Random(20261212)
        a=NeighborhoodCountDelta((2,3,4,5,6))
        b=OccupancyCountDelta(a.sizes)
        opts=(None,(0,),(1,),(0,1),(1,2),(2,3),(3,4),(7,),(7,8))
        for _ in range(500):
            edits={i:rng.choice(opts) for i in rng.sample(range(9),rng.randrange(5))}
            self.compare(a,b,edits)

    def test_all_live_caps_and_exact_retry(self):
        seed={0:[0,1],1:[0,1],2:[1,2],3:[1,2]}
        edits={0:[1,2],2:[0,1],4:[0,1]}
        a=OccupancyCountDelta((2,4,6))
        b=OccupancyCountDelta(a.sizes)
        self.assertEqual(a.apply(seed),b.apply(seed))
        complete=b.apply(edits)
        saved=internal(a)
        keys=("postings","branches","cells","coefficients","types","probes",
              "occupancies","incidences","convolutions","ball_types")
        caps={}
        for key in keys:
            name="peak_ball" if key=="ball_types" else key
            value=getattr(complete.work,name)
            self.assertGreater(value,0,key)
            caps[key]=value
            for cap in (0,value-1):
                r=a.apply(edits,OccupancyBudget(**{key:cap}))
                self.assertEqual((r.status,r.reason),("UNKNOWN",key))
                self.assertEqual(getattr(r.work,name),cap)
                self.assertIsNone(r.rows)
                self.assertEqual(internal(a),saved)
        self.assertEqual(a.apply(edits,OccupancyBudget(vectors=0,**caps)),complete)
        self.assertEqual(internal(a),internal(b))
        self.assertEqual(a.apply({},OccupancyBudget(vectors=0,**dict.fromkeys(keys,0))).status,
                         "COMPLETE")
        with self.assertRaises(ValueError):
            a.apply({0:[1,1]})
        with self.assertRaises(ValueError):
            OccupancyBudget(convolutions=-1)

    def test_chain_locality_and_high_multiplicity(self):
        def run(n):
            a=NeighborhoodCountDelta((2,4,6))
            b=OccupancyCountDelta(a.sizes)
            for start in range(0,n,16):
                self.compare(a,b,{i:[i,i+1] for i in range(start,min(n,start+16))},False)
            x,y=self.compare(a,b,{100000:[15,16],100001:[17,18]},False)
            self.assertEqual(y.work.peak_ball,11)
            self.assertLess(y.work.occupancies,x.work.vectors)
            return y.work
        self.assertEqual(run(32),run(160))


if __name__=="__main__":
    unittest.main()
