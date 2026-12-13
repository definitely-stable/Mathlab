"""Independent enumeration by support graph + positive multiplicities.

Canonical code is the lexicographically MAXIMAL adjacency vector,
not the production minimum edge-occurrence sequence.
"""
from collections import Counter
from itertools import combinations, permutations
from math import comb, factorial
import unittest
import random

from app_gio02c2e1_catalog import catalog,weighted_counts,rooted_delta


def compositions(k,t):
    if t==1:
        yield (k,)
    else:
        for x in range(1,k-t+2):
            for tail in compositions(k-x,t-1):
                yield (x,)+tail


def code(edges,n):
    matrix=[[0]*n for _ in range(n)]
    for u,v,m in edges:
        matrix[u][v]=matrix[v][u]=m
    pairs=tuple(combinations(range(n),2))
    return max(tuple(matrix[p[u]][p[v]] for u,v in pairs)
               for p in permutations(range(n)))


def valid(edges,n):
    deg=[0]*n
    graph=[set() for _ in range(n)]
    for u,v,m in edges:
        deg[u]+=m
        deg[v]+=m
        graph[u].add(v)
        graph[v].add(u)
    if min(deg)<2:
        return False
    todo=[0]
    seen={0}
    while todo:
        for v in graph[todo.pop()]-seen:
            seen.add(v)
            todo.append(v)
    return len(seen)==n


def independent(k,n):
    groups=Counter()
    pairs=tuple(combinations(range(n),2))
    for t in range(n-1,min(k,len(pairs))+1):
        for support in combinations(pairs,t):
            for multiplicities in compositions(k,t):
                edges=tuple((*e,m) for e,m in zip(support,multiplicities))
                if valid(edges,n):
                    groups[code(edges,n)]+=1
    return groups


def literal(counts,k):
    """Enumerate original owner IDs, not embeddings or binomial weights."""
    owners=[e for e,n in counts.items() for _ in range(n)]
    patterns=catalog(k)
    lookup={(p.vertices,code(p.edges,p.vertices)):i for i,p in enumerate(patterns)}
    result=[0]*len(patterns)
    for selected in combinations(range(len(owners)),k):
        es=Counter(owners[i] for i in selected)
        vertices=sorted({v for e in es for v in e})
        index={v:i for i,v in enumerate(vertices)}
        edges=tuple((index[u],index[v],m) for (u,v),m in es.items())
        if valid(edges,len(vertices)):
            result[lookup[len(vertices),code(edges,len(vertices))]]+=1
    return tuple(result)


EXPECTED={2:(1,),3:(1,1),4:(1,2,1),5:(1,3,4,1),6:(1,5,12,7,1)}
LABELED={2:(1,),3:(1,1),4:(1,6,3),5:(1,12,42,12),6:(1,19,149,325,60)}


class CatalogTests(unittest.TestCase):
    def test_complete_independent_support_compositions(self):
        for k in EXPECTED:
            patterns=catalog(k)
            for n in range(2,k+1):
                group=independent(k,n)
                actual={code(p.edges,n):p.labeled_count for p in patterns if p.vertices==n}
                self.assertEqual(len(actual),sum(p.vertices==n for p in patterns))
                self.assertEqual(actual,group)
                self.assertEqual(len(group),EXPECTED[k][n-2])
                self.assertEqual(sum(group.values()),LABELED[k][n-2])

    def test_symmetry_metadata(self):
        for k in EXPECTED:
            for p in catalog(k):
                self.assertTrue(valid(p.edges,p.vertices))
                self.assertEqual(sum(m for u,v,m in p.edges),k)
                self.assertEqual(sum(p.degrees),2*k)
                self.assertEqual(p.beta,k-p.vertices+1)
                m={(u,v):a for u,v,a in p.edges}
                autos=[]
                for q in permutations(range(p.vertices)):
                    if all(m.get(tuple(sorted((q[u],q[v]))),0)==a for (u,v),a in m.items()):
                        autos.append(q)
                self.assertEqual(len(autos),p.automorphisms)
                self.assertEqual(p.labeled_count*p.automorphisms,factorial(p.vertices))
                self.assertEqual(set(m),{e for block in p.edge_orbits for e in block})
                self.assertEqual(len(m),sum(map(len,p.edge_orbits)))
                for block in p.edge_orbits:
                    u,v=block[0]
                    self.assertEqual(set(block),{tuple(sorted((q[u],q[v]))) for q in autos})
                    stabilizer=sum(tuple(sorted((q[u],q[v])))==(u,v) for q in autos)
                    self.assertEqual(stabilizer*len(block),p.automorphisms)

    def test_each_pattern_embeds_once_at_own_size(self):
        for k in EXPECTED:
            for i,p in enumerate(catalog(k)):
                weights={(u,v):a for u,v,a in p.edges}
                expected=tuple(int(j==i) for j in range(len(catalog(k))))
                self.assertEqual(weighted_counts(weights,k),expected)
                for e in weights:
                    self.assertEqual(rooted_delta(weights,k,e,weights[e]-1),
                                     tuple(-v for v in expected))

    def test_literal_and_rooted_random(self):
        rng=random.Random(20261213)
        edges=list(combinations(range(5),2))
        for _ in range(45):
            counts=dict(Counter(rng.choices(edges,k=rng.randrange(4,10))))
            e=rng.choice(edges)
            new=rng.randrange(4)
            target={**counts,e:new}
            for k in (3,4,5,6):
                a=weighted_counts(counts,k)
                b=weighted_counts(target,k)
                self.assertEqual(a,literal(counts,k))
                self.assertEqual(b,literal(target,k))
                self.assertEqual(rooted_delta(counts,k,e,new),tuple(y-x for x,y in zip(a,b)))

    def test_high_multiplicity_and_new_vertices(self):
        n=10**9
        for k in EXPECTED:
            counts={(2,2**128):n}
            a=weighted_counts(counts,k)
            self.assertEqual(sum(a),comb(n,k))
            self.assertEqual(a[0],comb(n,k))
            self.assertEqual(sum(rooted_delta(counts,k,(2,2**128),n+1)),comb(n,k-1))
            self.assertEqual(sum(rooted_delta({},k,(10,11),n)),comb(n,k))
        self.assertGreater(comb(n,6),2**64)

    def test_bounds_and_invalid(self):
        for k in (1,7,True,3.0):
            with self.assertRaises(ValueError):
                catalog(k)
        for counts in ({(1,0):1},{(0,0):1},{(0,1):-1},{(False,1):1},
                       {(0,1):True},{(i,i+1):1 for i in range(8)}):
            with self.assertRaises(ValueError):
                weighted_counts(counts,5)
        with self.assertRaises(ValueError):
            rooted_delta({(i,i+1):1 for i in range(7)},6,(10,11),1)


if __name__=="__main__":
    unittest.main()
