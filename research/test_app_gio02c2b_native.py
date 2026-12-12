"""Native comparator contract tests. No fake package or fallback to Python."""
import itertools
import random
import unittest
from importlib.util import find_spec

from app_gio02c2a_triangles import LocalTriangles
from app_gio02c2b_native import DynGTriangles, DynGPhasedTriangles, MAX_VERTICES
from test_app_gio02c2a_triangles import oracle, target


@unittest.skipUnless(find_spec("dyng"),"optional native comparator not installed")
class NativeTriangleTests(unittest.TestCase):
    def compare(self,engines,edits):
        old=engines[0].snapshot()[0]
        new=target(old,edits)
        expected=oracle(old,new)
        d,a=len(old-new),len(new-old)
        for e in engines:
            r=e.apply(edits)
            self.assertEqual((r.status,r.rows),("COMPLETE",(expected,)))
            self.assertEqual(e.snapshot(),(frozenset(new),expected.after))
            w=r.work
            self.assertEqual((w["removed_edges"],w["added_edges"]),(d,a))
            if isinstance(e,DynGTriangles):
                self.assertEqual(w["native_calls"],
                    int(bool(d))+int(bool(a)) if e.phased else int(bool(d+a)))
                self.assertEqual(w["frontier_visits"],d+a)
                self.assertEqual(w["triangles_removed"],expected.removed)
                self.assertEqual(w["triangles_added"],expected.created)
                self.assertEqual(e.tri.graph_version,e.graph.version)
        return expected

    def test_all_four_vertex_transitions(self):
        edges=tuple(itertools.combinations(range(4),2))
        states=[{e for i,e in enumerate(edges) if mask&(1<<i)} for mask in range(64)]
        for old in states:
            for new in states:
                engines=[LocalTriangles(),DynGTriangles(),DynGPhasedTriangles()]
                self.compare(engines,dict.fromkeys(old,True))
                self.compare(engines,{e:e in new for e in edges})

    def test_seeded_growth_noops_and_empty_state(self):
        rng=random.Random(20261212)
        engines=[LocalTriangles(),DynGTriangles(),DynGPhasedTriangles()]
        edges=list(itertools.combinations(range(10),2))
        for _ in range(500):
            edits={e:rng.choice((True,False)) for e in rng.sample(edges,rng.randrange(12))}
            self.compare(engines,edits)
        self.compare(engines,dict.fromkeys(edges,False))
        for e in engines[1:]:
            before=e.graph.version
            self.assertEqual(e.apply({(900,901):False}).work["native_calls"],0)
            self.assertEqual(e.graph.version,before)
            self.assertEqual(e.snapshot(),(frozenset(),0))
        self.compare(engines,{(7,999):True,(8,999):True,(7,8):True})
        self.assertEqual(engines[1].snapshot()[1],1)

    def test_zero_net_churn_and_multi_edge_ownership(self):
        engines=[LocalTriangles(),DynGTriangles(),DynGPhasedTriangles()]
        self.compare(engines,{(0,1):True,(0,2):True,(1,2):True})
        row=self.compare(engines,{(0,2):False,(1,2):False,(0,3):True,(1,3):True})
        self.assertEqual((row.created,row.removed,row.preserved),(1,1,0))
        self.compare(engines,{(0,3):True,(8,9):False})
        row=self.compare(engines,{(0,1):False,(0,3):False,(1,3):False})
        self.assertEqual(row.removed,1)
        self.compare(engines,dict.fromkeys(itertools.combinations(range(6),2),True))
        self.compare(engines,{(0,1):False,(0,2):False,(1,2):False,(4,6):True,(5,6):True})

    def test_high_degree_and_exact_counter(self):
        engines=[LocalTriangles(),DynGTriangles(),DynGPhasedTriangles()]
        self.compare(engines,{(0,v):True for v in range(1,49)})
        self.compare(engines,{(0,v):True for v in range(49,81)})
        self.assertEqual(self.compare(engines,{(1,2):True}).created,1)
        self.compare(engines,{(0,1):False,(0,2):False,(2,3):True})
        for e in engines[1:]:
            e.graph.check_integrity(resources=e.resources)
            full=e.dyng.triangle_delta.compute(e.graph,resources=e.resources)
            self.assertEqual(full.count,e.tri.count)

    def test_invalid_before_native_and_poison_on_injected_failure(self):
        for cls in (DynGTriangles,DynGPhasedTriangles):
            e=cls(max_edits=3)
            e.apply({(0,1):True,(1,2):True,(0,2):True})
            saved=e.snapshot()
            v=e.graph.version
            for bad in ({(1,0):True},{(0,0):True},{(0,1):1},
                        {(False,1):True},{(0,MAX_VERTICES):True},
                        {(0,i):True for i in range(1,5)},[]):
                with self.assertRaises(ValueError):
                    e.apply(bad)
                self.assertEqual(e.snapshot(),saved)
                self.assertEqual(e.graph.version,v)
            # Inject a failure AFTER the actual native update, not a
            # claim about what the library does on its own failures.
            original=e._native_update
            def fail(d,a):
                original(d,a)
                raise RuntimeError("injected post-native failure")
            e._native_update=fail
            with self.assertRaisesRegex(RuntimeError,"injected"):
                e.apply({(0,1):False,(0,3):True})
            self.assertTrue(e.poisoned)
            with self.assertRaisesRegex(RuntimeError,"poisoned"):
                e.snapshot()
            with self.assertRaisesRegex(RuntimeError,"poisoned"):
                e.apply({})


if __name__=="__main__":
    unittest.main()
