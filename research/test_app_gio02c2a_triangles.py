"""Independent graph triple oracle and stable-identity negative controls."""
import itertools
import random
import unittest
from importlib.util import find_spec

from app_gio02b1_factorized import CountRow
from app_gio02c1_adaptive import AdaptiveBudget
from app_gio02c1b_fused import LazyFusedCountDelta
from app_gio02c2a_triangles import (
    MathlabTriangles, LocalTriangles, NetworkXTriangles, edge_id, id_edge,
)
from test_app_gio02c1a_compact import raw


def vertex_triangles(edges):
    vertices=sorted({v for e in edges for v in e})
    return {t for t in itertools.combinations(vertices,3)
            if set(itertools.combinations(t,2))<=edges}


def oracle(old,new):
    a,b=vertex_triangles(old),vertex_triangles(new)
    return CountRow(3,len(a),len(b),len(b-a),len(a-b),len(a&b))


def target(old,edits):
    return (old-{e for e,p in edits.items() if not p}) | {
        e for e,p in edits.items() if p}


class TriangleTests(unittest.TestCase):
    def compare(self,engines,edits):
        old=engines[0].snapshot()[0]
        new=target(old,edits)
        row=oracle(old,new)
        for e in engines:
            r=e.apply(edits)
            self.assertEqual(r.status,"COMPLETE",r)
            self.assertEqual(r.rows,(row,))
            self.assertEqual(e.snapshot(),(frozenset(new),row.after))
        return row

    def test_identity_roundtrip_and_domain(self):
        for v in range(1,100):
            for u in range(v):
                e=(u,v)
                self.assertEqual(id_edge(edge_id(e)),e)
        for e in ((0,2**128),(2**256-1,2**256),(1,2),(0,1)):
            self.assertEqual(id_edge(edge_id(e)),e)
        for e in ((1,1),(2,1),(-1,1),(False,1),(0,1,2),[0,1]):
            with self.assertRaises(ValueError):
                edge_id(e)
        for i in (-1,True,1.0):
            with self.assertRaises(ValueError):
                id_edge(i)

    def test_all_four_vertex_transitions(self):
        edges=tuple(itertools.combinations(range(4),2))
        states=[{e for i,e in enumerate(edges) if mask&(1<<i)} for mask in range(64)]
        for old in states:
            for new in states:
                engines=[MathlabTriangles(),LocalTriangles()]
                self.compare(engines,dict.fromkeys(old,True))
                self.compare(engines,{e:e in new for e in edges})

    def test_batch_churn_and_noops(self):
        a,b,c=(0,1),(0,2),(1,2)
        d,e=(0,3),(1,3)
        engines=[MathlabTriangles(),LocalTriangles()]
        self.compare(engines,{a:True,b:True,c:True})
        row=self.compare(engines,{b:False,c:False,d:True,e:True,a:True})
        self.assertEqual(row,CountRow(3,1,1,1,1,0))
        row=self.compare(engines,{d:True,(4,5):False})
        self.assertEqual(row,CountRow(3,1,1,0,0,1))
        row=self.compare(engines,{a:False,d:False,e:False})
        self.assertEqual(row,CountRow(3,1,0,0,1,0))
        self.assertFalse(engines[1].adj)
        # One triangle with three deleted edges is charged once.
        self.compare(engines,{a:True,b:True,c:True})
        self.assertEqual(self.compare(engines,{a:False,b:False,c:False}).removed,1)

    def test_non_equivalent_general_models(self):
        # Same original IDs survive a complete coordinate relabel.
        # Old/new edge intersection empty, yet identity churn preserved.
        e=LazyFusedCountDelta((3,),max_rank=2)
        self.assertEqual(e.apply({0:(0,1),1:(0,2),2:(1,2)}).rows[0].after,1)
        self.assertEqual(e.apply({0:(3,4),1:(3,5),2:(4,5)}).rows,
                         (CountRow(3,1,1,0,0,1),))
        # Three parallel owner supports satisfy the motif predicate
        # but are not a triangle in a simple graph.
        e=LazyFusedCountDelta((3,),max_rank=2)
        self.assertEqual(e.apply({i:(0,1) for i in range(3)}).rows[0].after,1)
        self.assertEqual(oracle(set(),{(0,1)}).after,0)

    def test_invalid_and_unknown_atomic(self):
        engines=[MathlabTriangles(max_edits=3),LocalTriangles(max_edits=3)]
        self.compare(engines,{(0,1):True,(0,2):True,(1,2):True})
        for e in engines:
            saved=e.snapshot()
            for edits in ({(1,0):True},{(0,0):True},{(0,2):1},
                          {(False,1):True},{(0,1):None},
                          {(0,i):True for i in range(1,5)},[]):
                with self.assertRaises(ValueError):
                    e.apply(edits)
                self.assertEqual(e.snapshot(),saved)
        a=MathlabTriangles(budget=AdaptiveBudget(ball_types=4))
        a.apply({(0,i):True for i in range(1,5)})
        saved=raw(a.engine)
        r=a.apply({(0,5):True})
        self.assertEqual((r.status,r.reason,r.rows),("UNKNOWN","ball_types",None))
        self.assertEqual(raw(a.engine),saved)
        self.assertEqual(a.apply({(0,4):False}).status,"COMPLETE")

    @unittest.skipUnless(find_spec("networkx"),"external dependency not installed")
    def test_networkx_seeded_and_exact_contract(self):
        engines=[MathlabTriangles(),LocalTriangles(),NetworkXTriangles()]
        rng=random.Random(20261212)
        edges=list(itertools.combinations(range(8),2))
        for _ in range(500):
            edits={e:rng.choice((True,False)) for e in rng.sample(edges,rng.randrange(9))}
            self.compare(engines,edits)
        self.compare(engines,{e:False for e in edges})
        self.assertEqual(engines[-1].graph.number_of_nodes(),0)
        self.assertEqual(engines[-1].apply({}).work["static_counts"],0)
        saved=engines[-1].snapshot()
        with self.assertRaises(ValueError):
            engines[-1].apply({(1,0):True})
        self.assertEqual(engines[-1].snapshot(),saved)


if __name__=="__main__":
    unittest.main()
