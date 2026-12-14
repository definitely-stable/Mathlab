"""Independent static and literal identity tests for K6 local derivatives."""
import itertools
import random
import unittest
from copy import deepcopy
from math import comb

from app_gio02c2e1_catalog import catalog,weighted_counts,rooted_delta
from test_app_gio02c2e1_catalog import literal
from app_gio02c2e3_rooted import RootBudget,compile_rooted,plans
from app_gio02c2e5a_rooted import (
    plans6,LocalRootedK6,FirstAnchorK6,GatedRootedK6,K6Budget)

METHODS=(FirstAnchorK6,LocalRootedK6,GatedRootedK6)
CAPS=tuple(RootBudget.__dataclass_fields__)


def raw(e):
    return e.snapshot(),deepcopy(e._adj)


def budget(**caps):
    return RootBudget(**{**vars(K6Budget),**caps})


class K6RootedTests(unittest.TestCase):
    def compare(self,engines,edge,n,literal_check=False):
        old,before=engines[0].snapshot()
        target={**old,edge:n}
        if not n:
            target.pop(edge)
        expected=weighted_counts(target,6)
        delta=rooted_delta(old,6,edge,n)
        if literal_check:
            self.assertEqual(expected,literal(target,6))
        self.assertEqual(tuple(a+b for a,b in zip(before,delta)),expected)
        results=[]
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
            results.append(r)
        self.assertLessEqual(results[1].work.probes,results[0].work.probes)
        for key in ("plans","orientations","bindings","embeddings"):
            self.assertEqual(getattr(results[0].work,key),getattr(results[1].work,key))
        return results

    def test_compiler_metadata_and_bridges(self):
        actual=plans6()
        self.assertEqual(len(actual),61)
        self.assertEqual(len(plans()),18)
        for k in (0,4,7,True,6.0):
            with self.assertRaises(ValueError):
                compile_rooted(k)
        for i,p in enumerate(catalog(6)):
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

    def test_every_pattern_and_support(self):
        for i,p in enumerate(catalog(6)):
            engines=[cls() for cls in METHODS]
            for u,v,n in p.edges:
                self.compare(engines,(u,v),n,True)
            self.assertEqual(engines[0].snapshot()[1],
                             tuple(int(i==j) for j in range(26)))
            for u,v,n in p.edges:
                r=self.compare(engines,(u,v),n-1,True)[0]
                self.assertEqual(sum(r.after),0)
                self.compare(engines,(u,v),n,True)

    def test_small_capacity_cube_and_random(self):
        edges=((0,1),(0,2),(1,2))
        for state in itertools.product(range(3),repeat=3):
            engines=[cls() for cls in METHODS]
            for e,n in zip(edges,state):
                self.compare(engines,e,n)
            for e,n in zip(edges,state):
                for v in (0,1,2,3):
                    self.compare(engines,e,v,True)
                self.compare(engines,e,n)
        rng=random.Random(20261214)
        engines=[cls() for cls in METHODS]
        edges=tuple(itertools.combinations(range(6),2))
        for _ in range(100):
            self.compare(engines,rng.choice(edges),rng.randrange(4))

    def test_bridge_root_new_vertices_and_bigint(self):
        engines=[cls() for cls in METHODS]
        self.compare(engines,(0,1),2,True)
        self.compare(engines,(2,3),3,True)
        self.assertEqual(sum(self.compare(engines,(0,2),1,True)[0].after),1)
        self.assertEqual(sum(self.compare(engines,(0,2),0,True)[0].after),0)
        self.assertEqual(sum(self.compare(engines,(1,3),1,True)[0].after),1)
        n=10**9
        for cls in METHODS:
            e=cls()
            r=e.assign((2,2**128),n)
            self.assertEqual(r.after[0],comb(n,6))
            self.assertGreater(r.after[0],2**64)
            self.assertEqual(e.assign((2,2**128),n+1).delta[0],comb(n,5))

    def test_budget_boundaries_and_noop(self):
        for cls in METHODS:
            a,b=cls(),cls()
            for e in itertools.combinations(range(5),2):
                self.assertEqual(a.assign(e,2),b.assign(e,2))
            complete=b.assign((0,1),3)
            self.assertEqual(complete.status,"COMPLETE")
            caps={k:getattr(complete.work,k) for k in CAPS}
            self.assertTrue(all(caps.values()),caps)
            saved=raw(a)
            for key,limit in caps.items():
                for cap in {0,limit-1}:
                    r=a.assign((0,1),3,budget(**{key:cap}))
                    self.assertEqual((r.status,r.reason,r.delta,r.before,r.after),
                                     ("UNKNOWN",key,None,None,None))
                    self.assertEqual(getattr(r.work,key),cap)
                    self.assertEqual(raw(a),saved)
            self.assertEqual(a.assign((0,1),3,budget(**caps)),complete)
            self.assertEqual(raw(a),raw(b))
            r=a.assign((0,1),3,budget(**dict.fromkeys(CAPS,0)))
            self.assertEqual(r.status,"COMPLETE")
            self.assertEqual(r.delta,(0,)*26)
            saved=raw(a)
            for e,n in (((0,0),1),((1,0),1),((0,1),-1),((False,1),1),((0,1),True)):
                with self.assertRaises(ValueError):
                    a.assign(e,n)
                self.assertEqual(raw(a),saved)

    def test_unrelated_background(self):
        def run(background):
            e=GatedRootedK6()
            for u,v in itertools.combinations(range(5),2):
                self.assertEqual(e.assign((u,v),2).status,"COMPLETE")
            for i in range(background):
                r=e.assign((100+2*i,101+2*i),1)
                self.assertEqual(r.delta,(0,)*26)
            r=e.assign((0,1),3)
            self.assertEqual(r.status,"COMPLETE")
            return r
        self.assertEqual(run(0),run(2048))

    def test_structural_gates_and_pendant_multiplicity(self):
        e=GatedRootedK6()
        r=e.assign((0,1),6,budget(plans=0,orientations=0,probes=0))
        self.assertEqual(r.after[0],1)
        self.assertEqual(r.work.coefficients,2)
        for v in range(2,66):
            r=e.assign((0,v),1,budget(plans=0,orientations=0,probes=0))
            self.assertEqual(r.delta,(0,)*26)
        r=e.assign((0,1),5)
        self.assertEqual(r.after,(0,)*26)
        engines=[cls() for cls in METHODS]
        self.compare(engines,(0,1),3,True)
        self.assertEqual(sum(self.compare(engines,(0,2),3,True)[0].after),1)
        self.compare(engines,(0,2),1,True)
        self.compare(engines,(0,2),0,True)


if __name__=="__main__":
    unittest.main()
