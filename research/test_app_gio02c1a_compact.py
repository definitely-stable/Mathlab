"""Independent ID oracle, compact representation invariants and metered ablations."""
import itertools
import random
import unittest
from collections import Counter
from copy import deepcopy

from app_gio02b1_factorized import FactorizedCountDelta
from app_gio02c1_adaptive import AdaptiveCountDelta, AdaptiveBudget
from app_gio02c1a_compact import (
    CompactAdaptiveCountDelta, DirectOnlyCountDelta,
    CompactDirectCountDelta, CompactEarlyCountDelta, _direct_only,
)
from test_app_gio02b2_components import literal_rows
from test_app_gio02b1_factorized import final_state
from test_app_gio02b3_sparse_vectors import reference


VARIANTS=(CompactAdaptiveCountDelta,DirectOnlyCountDelta,
          CompactDirectCountDelta,CompactEarlyCountDelta)
SHARED=("changed","old_balls","new_balls","move_anchors","peak_ball",
        "types","probes","postings")
CAPS=("postings","vectors","branches","cells","coefficients","types","probes",
      "occupancies","incidences","convolutions","dispatch","direct_blocks",
      "sparse_blocks","occupancy_blocks","ball_types")
UNIT=((0,1),(0,2),(0,3),(0,1,2),(0,2,3),(0,1,3))


def raw(e):
    return e.snapshot(),dict(e._groups),deepcopy(e._coords)


def check_index(test,e):
    groups=Counter(tuple(sorted(g)) for g in e.snapshot()[0].values())
    posts={}
    for g in groups:
        for c in g:
            posts.setdefault(c,set()).add(g)
    test.assertEqual(e._groups,groups)
    test.assertEqual(set(e._coords),set(posts))
    for c,expected in posts.items():
        test.assertEqual(set(e._posting_members(c)),expected)
        value=e._coords[c]
        if hasattr(e,"posting_snapshot") and len(expected)==1:
            test.assertIs(type(value),tuple)
            test.assertEqual(value,next(iter(expected)))
        else:
            test.assertIs(type(value),set)
            test.assertEqual(value,expected)
    if hasattr(e,"posting_snapshot"):
        test.assertEqual(e.posting_snapshot(),posts)


class CompactTests(unittest.TestCase):
    def compare(self,engines,edits,literal=True):
        before=engines[0].snapshot()[0] if literal else None
        a=engines[0].apply(edits)
        self.assertEqual(a.status,"COMPLETE",a)
        if literal:
            self.assertEqual(a.rows,literal_rows(before,final_state(before,edits),
                                                 engines[0].sizes))
        for e in engines:
            if e is engines[0]:
                r=a
            else:
                r=e.apply(edits)
            self.assertEqual(r.status,"COMPLETE",r)
            self.assertEqual(r.rows,a.rows)
            self.assertEqual(e.snapshot(),engines[0].snapshot())
            check_index(self,e)
            for key in SHARED:
                self.assertEqual(getattr(a.work,key),getattr(r.work,key))
            if type(e) is CompactAdaptiveCountDelta:
                self.assertEqual(a,r)
            if isinstance(e,DirectOnlyCountDelta):
                self.assertEqual(r.work.sparse_blocks,0)
                self.assertEqual(r.work.vectors,0)
            w=r.work
            self.assertEqual(w.direct_blocks+w.sparse_blocks+w.occupancy_blocks,
                             w.old_balls+w.new_balls+w.move_anchors)
        return a

    def test_promote_demote_remove_and_reuse(self):
        engines=[cls((2,3,4,6)) for cls in (AdaptiveCountDelta,)+VARIANTS]
        for edits in ({0:[0,1],1:[0,1]}, {2:[1,2]}, {3:[1,3]},
                      {2:None}, {3:None}, {0:None,1:[0,4]},
                      {1:None,9:[0,5]}, {10:[0,5]}, {9:None,10:None}):
            self.compare(engines,edits)
        self.assertTrue(all(not e._coords for e in engines))

    def test_exhaustive_small_and_seeded(self):
        states=list(itertools.product((None,(0,),(0,1),(1,2)),repeat=3))
        for seed in states:
            for target in states:
                engines=[cls((2,4,6)) for cls in
                         (AdaptiveCountDelta,CompactEarlyCountDelta)]
                self.compare(engines,dict(enumerate(seed)))
                self.compare(engines,dict(enumerate(target)))
        rng=random.Random(20261212)
        engines=[cls((2,3,4,5,6)) for cls in (AdaptiveCountDelta,)+VARIANTS]
        opts=(None,(0,),(1,),(0,1),(1,2),(2,3),(3,4),(7,),(7,8),
              (0,1,2,3,4,5,6,7))
        for _ in range(500):
            edits={i:rng.choice(opts) for i in rng.sample(range(9),rng.randrange(5))}
            self.compare(engines,edits)

    def test_joint_cell_isolation_not_type_isolation(self):
        # The old type is globally isolated but splits across new types.
        # Old singleton balls cannot justify a common one-cell shortcut.
        engines=[cls((2,3,4,6)) for cls in (AdaptiveCountDelta,)+VARIANTS]
        self.compare(engines,{i:[0,1] for i in range(4)})
        r=self.compare(engines,{0:[3,4],1:[3,4],2:[4,5],3:[4,5]})
        self.assertEqual(r.rows[2].preserved,1)
        self.compare(engines,{0:[0,1],1:[0,1],2:[0,1],3:[0,1]})
        # Same coordinate sets on different old/new cells need two-view test.
        self.compare(engines,{0:[6],1:[6],2:[7],3:[7]})

    def test_independent_direct_only_blocks(self):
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
                        work=Counter()
                        got=_direct_only(cells,(2,3,4,5,6),
                                         lambda k:work.update((k,)),common)
                        expected,_=reference(cells,(2,3,4,5,6),common)
                        self.assertEqual(got,expected)
                        self.assertEqual(work["direct_blocks"]+work["occupancy_blocks"],1)
                        self.assertLessEqual(work["dispatch"],2*len(cells))
                        self.assertEqual(work["vectors"],0)

    def test_all_live_caps_and_exact_retry(self):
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
            if cls is not CompactAdaptiveCountDelta:
                expect-={"vectors","sparse_blocks"}
            self.assertEqual(covered,expect)
            self.assertEqual(a.apply({},AdaptiveBudget(**dict.fromkeys(CAPS,0))).status,
                             "COMPLETE")
            saved=raw(a)
            with self.assertRaises(ValueError):
                a.apply({0:[1,1]})
            self.assertEqual(raw(a),saved)

    def test_large_exact_and_singleton_representation(self):
        a=FactorizedCountDelta((2,4,6))
        b=CompactEarlyCountDelta(a.sizes)
        for start in range(0,20000,64):
            edits={i:[0] for i in range(start,min(20000,start+64))}
            self.assertEqual(a.apply(edits).rows,b.apply(edits).rows)
        x,y=a.apply({20000:[0]}),b.apply({20000:[0]})
        self.assertEqual(x.rows,y.rows)
        self.assertGreater(y.rows[-1].created,2**64)
        self.assertEqual(b._coords,{0:(0,)})
        self.assertEqual(y.work.occupancy_blocks,0)
        check_index(self,b)
        # Promote then demote in a legal arbitrary-topology transaction.
        r=b.apply({30000:[0,1]})
        self.assertEqual(r.status,"COMPLETE")
        self.assertIs(type(b._coords[0]),set)
        self.assertEqual(b.apply({30000:None}).status,"COMPLETE")
        self.assertEqual(b._coords,{0:(0,)})
        self.assertEqual(b.snapshot(),a.snapshot())


if __name__=="__main__":
    unittest.main()
