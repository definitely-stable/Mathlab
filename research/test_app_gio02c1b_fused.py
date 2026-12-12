"""Independent policy and ID-set oracles; exact lazy BFS and cap gates."""
import itertools
import random
import unittest
from collections import Counter
from math import comb

from app_gio02c1_adaptive import _adaptive_count, AdaptiveBudget
from app_gio02c1a_compact import CompactAdaptiveCountDelta
from app_gio02c1b_fused import (_select,_fused_count,CompactFusedCountDelta,
    NoSparseCountDelta,NoZeroCountDelta,NeitherCountDelta,LazyFusedCountDelta)
from test_app_gio02c1a_compact import CAPS,SHARED,UNIT,raw,check_index
from test_app_gio02b2_components import literal_rows
from test_app_gio02b1_factorized import final_state
from test_app_gio02b3_sparse_vectors import reference


VARIANTS=(CompactFusedCountDelta,NoSparseCountDelta,NoZeroCountDelta,
          NeitherCountDelta,LazyFusedCountDelta)
POLICIES=((True,True),(True,False),(False,True),(False,False))


def policy(cells,sizes,common,zero=True,sparse=True):
    """Declarative full scans, independent of production early exit."""
    live=[(set(g),set(h),n,u) for g,h,n,u in cells if n]
    active=[i for i,x in enumerate(live) if x[2]>x[3]]
    if not active or (zero and sum(x[2] for x in live)<min(sizes)):
        return "zero"
    assert len(active)==1
    root=active[0]
    for v in range(2 if common else 1):
        if not any(i!=root and x[v]&live[root][v] for i,x in enumerate(live)):
            return "isolated"
    if sparse and all(x[2]==1 for x in live) and set.intersection(*(x[0] for x in live)):
        p=len(live)
        v=sum(comb(p-1,k-1) for k in sizes)
        s=sum(comb(p-1,j-1) for j in range(1,min(p,max(sizes))+1))
        if v<=32 and s>=4*v:
            return "sparse"
    return "occupancy"


class FusedTests(unittest.TestCase):
    def block(self,cells,sizes,common,check_literal=True):
        expected,oldwork={},Counter()
        old=_adaptive_count(cells,sizes,lambda k:oldwork.update((k,)),common)
        if check_literal:
            expected,_=reference(cells,sizes,common)
            self.assertEqual(old,expected)
        for zero,sparse in POLICIES:
            name=policy(cells,sizes,common,zero,sparse)
            selectwork=Counter()
            got,_=_select(cells,sizes,lambda k:selectwork.update((k,)),common,
                          zero=zero,sparse=sparse)
            self.assertEqual(got,name)
            self.assertLessEqual(selectwork["dispatch"],2*len(cells)+max(sizes))
            w=Counter()
            result=_fused_count(cells,sizes,lambda k:w.update((k,)),common,
                                zero=zero,sparse=sparse)
            self.assertEqual(result,old)
            key="direct_blocks" if name in ("zero","isolated") else name+"_blocks"
            self.assertEqual(w[key],1)
            self.assertEqual(sum(w[k] for k in
                ("direct_blocks","sparse_blocks","occupancy_blocks")),1)
            if zero and sparse:
                for k in ("direct_blocks","sparse_blocks","occupancy_blocks",
                          "vectors","branches","occupancies","incidences","convolutions"):
                    self.assertEqual(w[k],oldwork[k],(k,cells,sizes,common))

    def test_exhaustive_blocks_both_views(self):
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
                    for common in (False,True):
                        self.block(cells,(2,3,4,5,6),common)
        for cells in ([],[((0,),(0,),0,0)],[((0,),(0,),2,2)]):
            self.block(cells,(2,4,6),False)

    def test_policy_boundaries_and_monotonicity(self):
        for p in range(1,9):
            cells=[((0,i+1),(0,i+10),1,int(i!=p//2)) for i in range(p)]
            # Every nonempty subset of permitted requested sizes.
            for mask in range(1,32):
                sizes=tuple(k for k in range(2,7) if mask & (1<<(k-2)))
                self.block(cells,sizes,True)
        # Sparse eligibility fails late; root is late, zero must not
        # be decided from a prefix; zero-capacity cells irrelevant.
        cells=[((0,1),(1,2),1,1),((0,2),(2,3),0,0),
               ((0,3),(3,4),2,2),((0,4),(1,4),1,0)]
        self.block(cells,(4,6),True)
        # No-zero may select sparse with V=0. This preserves the
        # original sparse inequality, not a secretly added zero gate.
        cells=[((0,1),(0,1),1,0),((0,2),(0,2),1,1)]
        self.assertEqual(policy(cells,(6,),False,False,True),"sparse")
        self.block(cells,(6,),False)

    def test_seeded_block_permutations(self):
        rng=random.Random(61012)
        types=((0,),(0,1),(1,2),(2,3),(3,4),(7,),(7,8))
        for _ in range(600):
            p=rng.randrange(1,7)
            keys=rng.sample(list(itertools.product(types,repeat=2)),p)
            root=rng.randrange(p)
            cells=[]
            for i,(g,h) in enumerate(keys):
                n=rng.randrange(1,4) if i==root else rng.randrange(4)
                u=rng.randrange(n) if i==root else n
                cells.append((g,h,n,u))
            sizes=tuple(sorted(rng.sample(range(2,7),rng.randrange(1,6))))
            self.block(cells,sizes,True)
            rng.shuffle(cells)
            self.block(cells,sizes,True)

    def compare(self,engines,edits,literal=True):
        before=engines[0].snapshot()[0] if literal else None
        a=engines[0].apply(edits)
        self.assertEqual(a.status,"COMPLETE",a)
        if literal:
            self.assertEqual(a.rows,literal_rows(before,final_state(before,edits),
                                                 engines[0].sizes))
        results=[a]
        for e in engines[1:]:
            r=e.apply(edits)
            self.assertEqual(r.status,"COMPLETE",r)
            self.assertEqual(a.rows,r.rows)
            self.assertEqual(e.snapshot(),engines[0].snapshot())
            check_index(self,e)
            for key in SHARED:
                self.assertEqual(getattr(a.work,key),getattr(r.work,key))
            if type(e) in (CompactFusedCountDelta,LazyFusedCountDelta):
                for key in ("direct_blocks","sparse_blocks","occupancy_blocks",
                            "vectors","branches","occupancies","incidences","convolutions"):
                    self.assertEqual(getattr(a.work,key),getattr(r.work,key))
            results.append(r)
        if len(engines)==6:
            self.assertEqual(results[1],results[-1])
        return results

    def test_exhaustive_transitions_and_seeded(self):
        states=list(itertools.product((None,(0,),(0,1),(1,2)),repeat=3))
        for seed in states:
            for target in states:
                engines=[cls((2,4,6)) for cls in
                         (CompactAdaptiveCountDelta,LazyFusedCountDelta)]
                self.compare(engines,dict(enumerate(seed)))
                self.compare(engines,dict(enumerate(target)))
        rng=random.Random(20261212)
        engines=[cls((2,3,4,5,6)) for cls in (CompactAdaptiveCountDelta,)+VARIANTS]
        opts=(None,(0,),(1,),(0,1),(1,2),(2,3),(3,4),(7,),(7,8),
              (0,1,2,3,4,5,6,7))
        for _ in range(500):
            edits={i:rng.choice(opts) for i in rng.sample(range(9),rng.randrange(5))}
            self.compare(engines,edits)

    def test_lazy_ball_overlay_and_radius_boundary(self):
        engines=[cls((2,4,6)) for cls in (CompactAdaptiveCountDelta,)+VARIANTS]
        # Root's first posting extinct in final view; born type shares
        # coordinate. Other branches include cycles and repeated probes.
        for edits in ({0:[0,1],1:[0,1],2:[1,2],3:[2,3],4:[3,4],5:[4,5],
                       6:[5,6],7:[6,7],8:[20]},
                      {2:None,9:[1,3],8:[0,9]}, {0:[40],1:[40]},
                      {9:None,8:None}, {0:[0,1],1:[0,1]}, {2:[1,2]}):
            self.compare(engines,edits)
        def run(n):
            engines=[cls((2,4,6)) for cls in
                     (CompactAdaptiveCountDelta,CompactFusedCountDelta,LazyFusedCountDelta)]
            for start in range(0,n,16):
                self.compare(engines,{i:[i,i+1] for i in range(start,min(n,start+16))},False)
            a,b,c=self.compare(engines,{100000:[15,16],100001:[17,18]},False)
            self.assertEqual(b,c)
            self.assertEqual(c.work.peak_ball,11)
            return c.work
        self.assertEqual(run(32),run(160))

    def test_all_live_caps_retry(self):
        fixtures=[
            ((2,4,6),{0:[0,1],1:[0,1],2:[1,2],3:[1,2]},
             {0:[1,2],2:[0,1],4:[0,1],5:[9]}),
            ((6,),dict(enumerate(UNIT[:-1])),{5:UNIT[-1]}),
            ((2,4,6),{0:[0],1:[0],2:[1],3:[1]},{0:[1],2:[0]}),
        ]
        for cls in VARIANTS:
            covered=set()
            for sizes,seed,edits in fixtures:
                a,b=cls(sizes),cls(sizes)
                self.assertEqual(a.apply(seed),b.apply(seed))
                complete=b.apply(edits)
                self.assertEqual(complete.status,"COMPLETE",complete)
                saved=raw(a)
                caps={}
                for key in CAPS:
                    name="peak_ball" if key=="ball_types" else key
                    value=getattr(complete.work,name)
                    caps[key]=value
                    if not value:
                        continue
                    covered.add(key)
                    for cap in {0,value-1}:
                        r=a.apply(edits,AdaptiveBudget(**{key:cap}))
                        self.assertEqual((r.status,r.reason),("UNKNOWN",key))
                        self.assertIsNone(r.rows)
                        self.assertEqual(getattr(r.work,name),cap)
                        self.assertEqual(raw(a),saved)
                self.assertEqual(a.apply(edits,AdaptiveBudget(**caps)),complete)
                self.assertEqual(raw(a),raw(b))
            expect=set(CAPS)
            if cls in (NoSparseCountDelta,NeitherCountDelta):
                expect-={"vectors","sparse_blocks"}
            self.assertEqual(covered,expect)
            self.assertEqual(a.apply({},AdaptiveBudget(**dict.fromkeys(CAPS,0))).status,
                             "COMPLETE")
            with self.assertRaises(ValueError):
                a.apply({0:[1,1]})


if __name__=="__main__":
    unittest.main()
