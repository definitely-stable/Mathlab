"""Independent static/original-ID oracle for local K5 capacity edits."""
import itertools
import random
import unittest
from copy import deepcopy
from math import comb

from app_gio02c2e1_catalog import catalog,weighted_counts,rooted_delta
from test_app_gio02c2e1_catalog import literal
from app_gio02c2e3_rooted import plans,LocalRootedK5,FirstAnchorK5,RootBudget

CAPS=tuple(RootBudget.__dataclass_fields__)


def raw(e):
    return e.snapshot(),deepcopy(e._adj)


class RootedTests(unittest.TestCase):
    def compare(self,engines,edge,n,literal_check=False):
        old,before=engines[0].snapshot()
        target={**old,edge:n}
        if not n:
            target.pop(edge)
        expected=weighted_counts(target,5)
        delta=rooted_delta(old,5,edge,n)
        if literal_check:
            self.assertEqual(expected,literal(target,5))
        self.assertEqual(tuple(a+b for a,b in zip(before,delta)),expected)
        for e in engines:
            r=e.assign(edge,n)
            self.assertEqual((r.status,r.before,r.after,r.delta),
                             ("COMPLETE",before,expected,delta))
            self.assertEqual(e.snapshot(),(target,expected))
            index={}
            for u,v in target:
                index.setdefault(u,set()).add(v)
                index.setdefault(v,set()).add(u)
            self.assertEqual(e._adj,index)
        return expected

    def test_compiler_metadata_and_bridge(self):
        actual=plans()
        self.assertEqual(len(actual),18)
        for i,p in enumerate(catalog(5)):
            weights={(u,v):n for u,v,n in p.edges}
            local=[q for q in actual if q.pattern==i]
            self.assertEqual([q.root for q in local],[r[0] for r in p.edge_orbits])
            for q,orbit in zip(local,p.edge_orbits):
                self.assertEqual(q.multiplicity,weights[q.root])
                self.assertEqual(q.stabilizer*len(orbit),p.automorphisms)
                seen=set(q.root)
                edges={}
                for v,cs in q.steps:
                    self.assertNotIn(v,seen)
                    self.assertTrue(cs)
                    self.assertEqual(dict(cs),{u:weights[tuple(sorted((u,v)))]
                        for u in seen if tuple(sorted((u,v))) in weights})
                    for u,n in cs:
                        edges[tuple(sorted((u,v)))]=n
                    seen.add(v)
                self.assertEqual(seen,set(range(p.vertices)))
                self.assertEqual(edges,{e:n for e,n in weights.items() if e!=q.root})
                connected={q.root[0]}
                for _ in range(p.vertices):
                    connected|={v for u,v in edges if u in connected}|{
                                u for u,v in edges if v in connected}
                self.assertEqual(q.bridge,q.root[1] not in connected)

    def test_each_pattern_and_each_root(self):
        for i,p in enumerate(catalog(5)):
            engines=[LocalRootedK5(),FirstAnchorK5()]
            for u,v,n in p.edges:
                self.compare(engines,(u,v),n,True)
            self.assertEqual(engines[0].snapshot()[1],
                             tuple(int(i==j) for j in range(9)))
            for u,v,n in p.edges:
                self.assertEqual(sum(self.compare(engines,(u,v),n-1,True)),0)
                self.compare(engines,(u,v),n,True)

    def test_small_capacity_cube_and_random(self):
        edges=((0,1),(0,2),(1,2))
        for state in itertools.product(range(3),repeat=3):
            engines=[LocalRootedK5(),FirstAnchorK5()]
            for e,n in zip(edges,state):
                self.compare(engines,e,n)
            for e,n in zip(edges,state):
                for v in (0,1,2,3):
                    self.compare(engines,e,v,True)
                self.compare(engines,e,n)
        rng=random.Random(20261213)
        engines=[LocalRootedK5(),FirstAnchorK5()]
        edges=tuple(itertools.combinations(range(6),2))
        for _ in range(120):
            self.compare(engines,rng.choice(edges),rng.randrange(4))

    def test_bridge_root_new_vertices_and_bigint(self):
        engines=[LocalRootedK5(),FirstAnchorK5()]
        self.compare(engines,(0,1),2,True)
        self.compare(engines,(2,3),2,True)
        self.assertEqual(sum(self.compare(engines,(0,2),1,True)),1)
        self.assertEqual(sum(self.compare(engines,(0,2),0,True)),0)
        self.assertEqual(sum(self.compare(engines,(1,3),1,True)),1)
        n=10**9
        e=LocalRootedK5()
        r=e.assign((2,2**128),n)
        self.assertEqual(r.after[0],comb(n,5))
        self.assertGreater(r.after[0],2**64)
        self.assertEqual(e.assign((2,2**128),n+1).delta[0],comb(n,4))

    def test_budget_boundaries_and_noop(self):
        for cls in (LocalRootedK5,FirstAnchorK5):
            a,b=cls(),cls()
            for e in itertools.combinations(range(5),2):
                self.assertEqual(a.assign(e,2),b.assign(e,2))
            complete=b.assign((0,1),3)
            caps={k:getattr(complete.work,k) for k in CAPS}
            self.assertTrue(all(caps.values()),caps)
            saved=raw(a)
            for key,limit in caps.items():
                for cap in {0,limit-1}:
                    r=a.assign((0,1),3,RootBudget(**{key:cap}))
                    self.assertEqual((r.status,r.reason,r.delta,r.before,r.after),
                                     ("UNKNOWN",key,None,None,None))
                    self.assertEqual(getattr(r.work,key),cap)
                    self.assertEqual(raw(a),saved)
            self.assertEqual(a.assign((0,1),3,RootBudget(**caps)),complete)
            self.assertEqual(raw(a),raw(b))
            r=a.assign((0,1),3,RootBudget(**dict.fromkeys(CAPS,0)))
            self.assertEqual(r.status,"COMPLETE")
            self.assertEqual(r.delta,(0,)*9)
            saved=raw(a)
            for e,n in (((0,0),1),((1,0),1),((0,1),-1),((False,1),1),((0,1),True)):
                with self.assertRaises(ValueError):
                    a.assign(e,n)
                self.assertEqual(raw(a),saved)
        with self.assertRaises(ValueError):
            RootBudget(probes=-1)

    def test_unrelated_background_and_refusal_retry(self):
        def run(background):
            e=LocalRootedK5()
            for u,v in itertools.combinations(range(5),2):
                e.assign((u,v),2)
            for i in range(background):
                r=e.assign((100+2*i,101+2*i),1)
                self.assertEqual(r.delta,(0,)*9)
            r=e.assign((0,1),3)
            self.assertEqual(r.status,"COMPLETE")
            return r
        self.assertEqual(run(0),run(2048))

    def test_anchor_choice_skew(self):
        # Dense core with a high-degree endpoint. Check exact equivalence,
        # not a universal bound on probes across different anchors.
        a,b=LocalRootedK5(),FirstAnchorK5()
        for e in itertools.combinations(range(5),2):
            a.assign(e,2);b.assign(e,2)
        for v in range(10,74):
            a.assign((0,v),1);b.assign((0,v),1)
        x,y=a.assign((0,1),3),b.assign((0,1),3)
        self.assertEqual((x.status,x.delta,x.after),(y.status,y.delta,y.after))
        self.assertLess(x.work.probes,y.work.probes)


if __name__=="__main__":
    unittest.main()
