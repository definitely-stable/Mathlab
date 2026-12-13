"""Independent degree/connectivity and literal original-ID oracles."""
from collections import Counter
from itertools import combinations,combinations_with_replacement
from math import comb
import random
import unittest

from app_gio02c2e2_completion import (
    profile,completions,completion_cells,extension_possible,common_strata,MAX_CELLS)
from app_gio02c2d_four import _complete4
from app_gio02c2c_weighted import _complete
from app_gio02c2e1_catalog import catalog


def qualifies(edges):
    degree=Counter(v for e in edges for v in e)
    if not degree or min(degree.values())<2:
        return False
    # Independent union-find, not the production component traversal.
    parent={v:v for v in degree}
    def root(v):
        while parent[v]!=v:
            v=parent[v]
        return v
    for u,v in edges:
        parent[root(u)]=root(v)
    return len({root(v) for v in degree})==1


def literal_completion(edges,universe):
    return tuple(e for e in combinations(sorted(universe),2) if qualifies(edges+(e,)))


def literal_minimum(edges):
    candidates=list(combinations(sorted({v for e in edges for v in e}),2))
    if not edges:
        return 2
    for r in range(len(edges)+1):
        for extra in combinations_with_replacement(candidates,r):
            if qualifies(edges+extra):
                return r
    raise AssertionError("existing-vertex augmentation should suffice")


def literal_strata(cells,k):
    owners=[c for c,n in cells.items() for _ in range(n)]
    result=[0]*k
    for ids in combinations(range(len(owners)),k):
        chosen=[owners[i] for i in ids]
        j=sum(g!=h for g,h in chosen)
        if j and qualifies(tuple(g for g,h in chosen)) and qualifies(tuple(h for g,h in chosen)):
            result[j-1]+=1
    return tuple(result)


def cases():
    cycle5=tuple(tuple(sorted((i,(i+1)%5))) for i in range(5))
    cycle6=tuple(tuple(sorted((i,(i+1)%6))) for i in range(6))
    square=((0,1),(1,2),(2,3),(0,3))
    return {
        "cycle5_relabel":{(g,tuple(v+10 for v in g)):1 for g in cycle5},
        "cycle6_relabel":{(g,tuple(v+10 for v in g)):1 for g in cycle6},
        "bridge_disjoint_move":{((0,1),(0,1)):3,((2,3),(2,3)):2,((0,2),(1,3)):1},
        "positive_16_cells":{(g,tuple(v+10 for v in h)):1 for g in square for h in square},
        "negative_star":{((0,i),(100,100+i)):1 for i in range(1,13)},
        "joint_leaf_deficit":{**{((i,i+1),(10+i,11+i)):1 for i in range(4)},
                               ((0,4),(0,4)):2,((10,14),(10,14)):2},
        "mixed":{((0,1),(0,1)):2,((0,2),(0,2)):2,
                 ((1,2),(1,2)):1,((0,1),(0,2)):2,((1,2),(0,1)):1,
                 ((1,3),(2,3)):1,((0,3),(0,3)):1},
        "large_capacity":{((0,1),(10,11)):10**9},
    }


class CompletionTests(unittest.TestCase):
    def test_exhaustive_last_support(self):
        edges=tuple(combinations(range(6),2))
        for k in range(2,7):
            maximum=0
            for partial in combinations_with_replacement(edges,k-1):
                expected=literal_completion(partial,range(7))
                actual=completions(partial)
                self.assertEqual(actual,expected,partial)
                maximum=max(maximum,len(actual))
                if k==3:
                    e=_complete(*partial)
                    self.assertEqual(actual,() if e is None else (e,))
                if k==4:
                    self.assertEqual(set(actual),set(_complete4(*partial,lambda _:None)))
            self.assertEqual(maximum,1 if k==2 else comb(k-1,2))

    def test_exact_minimum_augmentation(self):
        edges=tuple(combinations(range(5),2))
        self.assertEqual(profile(()).minimum_edges,2)
        for length in range(1,5):
            for partial in combinations_with_replacement(edges,length):
                self.assertEqual(profile(partial).minimum_edges,literal_minimum(partial),partial)
        for partial,minimum in (
            (((0,1),(2,3),(4,5),(6,7),(8,9)),5),
            (((0,1),(0,1),(2,3),(2,3)),1),
            (((0,1),(0,2),(0,3),(0,4),(5,6)),3),
            (((0,1),(0,2),(0,3),(4,5),(4,5)),2),
        ):
            self.assertEqual(profile(partial).minimum_edges,minimum)

    def test_two_view_completions_and_joint_certificate(self):
        rng=random.Random(20261213)
        edges=tuple(combinations(range(6),2))
        for k in range(2,7):
            for _ in range(160):
                old=tuple(rng.choices(edges,k=k-1))
                new=tuple(rng.choices(edges,k=k-1))
                a,b=literal_completion(old,range(6)),literal_completion(new,range(6))
                for moved in (False,True):
                    expected={(g,h) for g in a for h in b if (g!=h)==moved}
                    self.assertEqual(set(completion_cells(old,new,moved=moved)),expected)
                    if expected:
                        self.assertTrue(extension_possible(old,new,int(moved),int(not moved)))
        old=tuple((i,i+1) for i in range(4))
        new=tuple((10+i,11+i) for i in range(4))
        self.assertTrue(extension_possible(old,new,0,1,joint=False))
        self.assertFalse(extension_possible(old,new,0,1))
        self.assertTrue(extension_possible(old,new,1,0))
        self.assertEqual(completion_cells(old,new,moved=True),(((0,4),(10,14)),))
        self.assertEqual(completion_cells(old,new,moved=False),())

    def test_no_false_prefix_rejections(self):
        rng=random.Random(12345)
        for k in range(2,7):
            patterns=catalog(k)
            for _ in range(160):
                a,b=rng.choice(patterns),rng.choice(patterns)
                old=[(u,v) for u,v,n in a.edges for _ in range(n)]
                new=[tuple(sorted((u+10,v+10))) for u,v,n in b.edges for _ in range(n)]
                # Include equal labels on some trials to create diagonal cells.
                if rng.randrange(2):
                    new=[(u-10,v-10) for u,v in new]
                rng.shuffle(old)
                rng.shuffle(new)
                for i in range(k+1):
                    m=sum(g!=h for g,h in zip(old[i:],new[i:]))
                    self.assertTrue(extension_possible(old[:i],new[:i],m,k-i-m))

    def compare(self,cells,k,expected):
        a,b,c=(common_strata(cells,k,mode) for mode in ("none","view","joint"))
        for r in (a,b,c):
            self.assertEqual(r.strata,expected)
        for x,y in ((a,b),(b,c)):
            for field in ("prefixes","completion_queries","candidate_cells","terms"):
                self.assertLessEqual(getattr(y.work,field),getattr(x.work,field))
        self.assertEqual(a.work.terms,b.work.terms)
        self.assertEqual(a.work.terms,c.work.terms)
        return a,b,c

    def test_literal_common_strata(self):
        for name,cells in cases().items():
            for k in range(2,7):
                expected=((0,)*(k-1)+(comb(10**9,k),) if name=="large_capacity"
                          else literal_strata(cells,k))
                self.compare(cells,k,expected)
        bridge=cases()["bridge_disjoint_move"]
        self.assertEqual(common_strata(bridge,5).strata,(3,0,0,0,0))
        self.assertEqual(common_strata(bridge,6).strata,(1,0,0,0,0,0))
        self.assertGreater(comb(10**9,6),2**64)
        rng=random.Random(20261213)
        edges=list(combinations(range(5),2))
        for _ in range(120):
            cells=dict(Counter((rng.choice(edges),rng.choice(edges)) for _ in range(rng.randrange(1,11))))
            for k in (3,4,5,6):
                self.compare(cells,k,literal_strata(cells,k))

    def test_invalid_and_large_labels(self):
        for edges in ((),((1,0),),((0,0),),((True,2),),((0,1),)*6):
            with self.assertRaises(ValueError):
                completions(edges)
        for cells in ({((0,1),(0,1)):-1},{((0,1),(2,3)):True},
                      {((0,1),(0,i)):1 for i in range(1,MAX_CELLS+2)}):
            with self.assertRaises(ValueError):
                common_strata(cells,5)
        with self.assertRaises(ValueError):
            extension_possible(((0,1),),(),1,1)
        with self.assertRaises(ValueError):
            common_strata({},True)
        with self.assertRaises(ValueError):
            common_strata({},5,"invalid")
        self.assertEqual(common_strata({},5).strata,(0,)*5)
        self.assertEqual(completions(((0,2**128),)*5),((0,2**128),))


if __name__=="__main__":
    unittest.main()
