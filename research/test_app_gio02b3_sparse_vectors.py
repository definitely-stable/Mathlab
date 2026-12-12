"""Exact independent vector oracle, transaction differential, and priced gates."""
import itertools
import random
import unittest
from collections import Counter
from math import comb, prod

from app_gio02b2_components import ComponentCountDelta, _weighted_vectors
from app_gio02b3_sparse_vectors import (
    SparseComponentCountDelta, SparseBudget, _sparse_vectors,
)
from test_app_gio02b2_components import internal, literal_rows, components
from test_app_gio02b1_factorized import final_state


def qualify(types):
    # Independent literal expanded-type predicate.
    union=set().union(*(set(g) for g in types))
    if any(sum(c in g for g in types)<2 for c in union):
        return False
    reach={0}
    while True:
        more={i for i,g in enumerate(types) if
              any(set(g).intersection(types[j]) for j in reach)}
        if more<=reach:
            return len(reach)==len(types)
        reach |= more


def reference(cells,sizes,common):
    totals=dict.fromkeys(sizes,0)
    leaves=0
    for z in itertools.product(*(range(min(n,max(sizes))+1) for _,_,n,u in cells)):
        k=sum(z)
        if k not in sizes or not any(x and n>u for x,(_,_,n,u) in zip(z,cells)):
            continue
        leaves+=1
        left=[g for x,(g,h,n,u) in zip(z,cells) for _ in range(x)]
        right=[h for x,(g,h,n,u) in zip(z,cells) for _ in range(x)]
        if qualify(left) and (not common or qualify(right)):
            totals[k]+=prod(comb(n,x) for x,(_,_,n,u) in zip(z,cells))-prod(
                comb(u,x) for x,(_,_,n,u) in zip(z,cells))
    return totals,leaves


class SparseTests(unittest.TestCase):
    def direct(self,cells,sizes,common):
        a,b=Counter(),Counter()
        old=_weighted_vectors(cells,sizes,lambda k:a.update((k,)),common)
        new=_sparse_vectors(cells,sizes,lambda k:b.update((k,)),common)
        ref,leaves=reference(cells,sizes,common)
        self.assertEqual(new,old)
        self.assertEqual(new,ref)
        self.assertEqual(b["vectors"],leaves)
        self.assertLessEqual(b["vectors"],a["vectors"])
        self.assertLessEqual(b["branches"],max(sizes)*leaves)
        p=sum(n>0 for _,_,n,u in cells)
        self.assertLessEqual(b["cells"],len(cells)+p+p*(len(sizes)+b["branches"]))
        self.assertLessEqual(b["coefficients"],2*p*max(sizes))
        return a,b

    def test_capacity_exhaustive_and_two_projections(self):
        types=((0,1),(1,2))
        keys=list(itertools.product(types,repeat=2))
        options=((0,0),(1,0),(1,1),(2,0),(2,1),(2,2))
        for counts in itertools.product(options,repeat=4):
            cells=[(*key,*cap) for key,cap in zip(keys,counts)]
            self.direct(cells,(2,3,4,6),True)
        # One-view cells with changed AND unchanged IDs in the same cell.
        self.direct([(types[0],types[0],5,4),(types[1],types[1],4,4)],
                    (2,4,6),False)

    def test_sparse_anchor_analytic_control(self):
        cells=[((i,),(i,),1,0 if i==0 else 1) for i in range(12)]
        a,b=self.direct(cells,(6,),True)
        self.assertEqual(a["vectors"],comb(17,6))
        self.assertEqual(b["vectors"],comb(11,5))
        self.assertLess(b["vectors"],a["vectors"])
        self.direct([((0,),(0,),10,10)],(2,4,6),False)
        self.direct([((0,),(0,),1,0)],(2,4,6),False)

    def compare(self,a,b,edits,literal=True):
        saved_a,saved_b=internal(a),internal(b)
        old=saved_b[0][0]
        final=final_state(old,edits)
        x,y=a.apply(edits),b.apply(edits)
        self.assertEqual(x.status,y.status)
        self.assertEqual(x.rows,y.rows)
        self.assertEqual(internal(a),internal(b))
        if x.status=="COMPLETE":
            if literal:
                self.assertEqual(y.rows,literal_rows(old,final,b.sizes))
            self.assertEqual(x.work.postings,y.work.postings)
            self.assertEqual(x.work.transition_pairs,y.work.transition_pairs)
            self.assertLessEqual(y.work.vectors,x.work.vectors)
            self.assertLessEqual(y.work.branches,max(b.sizes)*y.work.vectors)
        else:
            self.assertEqual(x.status,"OUT_OF_MODEL")
            self.assertEqual(internal(a),saved_a)
            self.assertEqual(internal(b),saved_b)
        return x,y

    def test_exhaustive_small_transactions(self):
        opts=(None,(0,),(0,1),(1,2))
        states=list(itertools.product(opts,repeat=3))
        for seed in states:
            if any(len(c)>2 for c in components(final_state({},dict(enumerate(seed))))):
                continue
            for target in states:
                a=ComponentCountDelta((2,3,4,6),max_types=2)
                b=SparseComponentCountDelta(a.sizes,max_types=2)
                self.compare(a,b,dict(enumerate(seed)))
                self.compare(a,b,dict(enumerate(target)))

    def test_mixed_and_relabel(self):
        a=ComponentCountDelta((2,3,4,5,6),max_types=3)
        b=SparseComponentCountDelta(a.sizes,max_types=3)
        rng=random.Random(20261212)
        opts=(None,(0,),(1,),(0,1),(1,2),(2,3),(4,),(4,5))
        for _ in range(400):
            edits={i:rng.choice(opts) for i in rng.sample(range(9),rng.randrange(5))}
            x,y=self.compare(a,b,edits)
            if x.status=="OUT_OF_MODEL":
                self.compare(a,b,{i:None for i in edits})
        a=ComponentCountDelta((2,4,6),max_types=2)
        b=SparseComponentCountDelta(a.sizes,max_types=2)
        self.compare(a,b,{0:[0,1],1:[0,1],2:[1,2],3:[1,2]})
        self.compare(a,b,{0:[4,5],1:[4,5],2:[5,6],3:[5,6]})

    def test_every_budget_exact_retry(self):
        seed={0:[0,1],1:[0,1],2:[1,2],3:[1,2]}
        edits={0:[1,2],2:[0,1],4:[0,1]}
        a=SparseComponentCountDelta((2,4,6),max_types=2)
        b=SparseComponentCountDelta(a.sizes,max_types=2)
        self.assertEqual(a.apply(seed),b.apply(seed))
        complete=b.apply(edits)
        saved=internal(a)
        fields=("postings","vectors","branches","cells","coefficients")
        for key in fields:
            for cap in (0,getattr(complete.work,key)-1):
                r=a.apply(edits,SparseBudget(**{key:cap}))
                self.assertEqual((r.status,r.reason),("UNKNOWN",key))
                self.assertIsNone(r.rows)
                self.assertEqual(internal(a),saved)
                self.assertEqual(getattr(r.work,key),cap)
        caps={k:getattr(complete.work,k) for k in fields}
        self.assertEqual(a.apply(edits,SparseBudget(**caps)),complete)
        self.assertEqual(internal(a),internal(b))
        self.assertEqual(a.apply({},SparseBudget(0,0,0,0,0)).status,"COMPLETE")
        with self.assertRaises(ValueError):
            a.apply({10:[0,0]})
        with self.assertRaises(ValueError):
            SparseBudget(branches=-1)

    def test_large_overlap_locality(self):
        def run(background):
            a=ComponentCountDelta((2,4,6),max_types=2)
            b=SparseComponentCountDelta(a.sizes,max_types=2)
            for start in range(0,20000,64):
                edits={i:([0,1] if i<10000 else [1,2])
                       for i in range(start,min(20000,start+64))}
                self.assertEqual(a.apply(edits).rows,b.apply(edits).rows)
            for start in range(0,background,64):
                edits={30000+i:[10+i] for i in range(start,min(background,start+64))}
                self.assertEqual(a.apply(edits).rows,b.apply(edits).rows)
            x,y=self.compare(a,b,{20000:[0,1]},literal=False)
            self.assertEqual(y.rows[-1].created,21656668249900002000)
            self.assertGreater(y.rows[-1].created,2**64)
            return x.work,y.work
        self.assertEqual(run(0),run(2048))


if __name__=="__main__":
    unittest.main()
