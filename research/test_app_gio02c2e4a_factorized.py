"""Differential and refusal gates for K5 factorization."""
import itertools
import random
import unittest
from collections import Counter
from math import comb
from copy import deepcopy

from app_gio02c2e4_churn import WeightedK5Delta,K5Budget
from app_gio02c2e4a_factorized import (
    GatedK5Delta,GroupedK5Delta,MarginK5Delta,FactorizedK5Delta,
    groups,_margin5)
from app_gio02c2e3_rooted import plans
from app_gio02c2e1_catalog import rooted_delta
from app_gio02c2e4_benchmark import cases,reference,census
from test_app_gio02b2_components import literal_rows
from test_app_gio02b1_factorized import final_state
from test_app_gio02c2c_weighted import assert_index
from test_app_gio02c2e4_churn import raw,CAPS

VARIANTS=(GatedK5Delta,GroupedK5Delta,MarginK5Delta,FactorizedK5Delta)


class FactorizedTests(unittest.TestCase):
    def compare(self,engines,edits):
        old=engines[0].snapshot()[0]
        new=final_state(old,edits)
        rows=literal_rows(old,new,(5,))
        out=[]
        for e in engines:
            r=e.apply(edits)
            self.assertEqual((r.status,r.rows),("COMPLETE",rows),r)
            self.assertEqual(e.snapshot(),(new,{5:rows[0].after}))
            assert_index(self,e)
            out.append(r)
        return out

    def test_group_partition_and_weighted_isomorphisms(self):
        actual=groups()
        self.assertEqual(len(actual),12)
        self.assertEqual(sorted(len(g[3]) for g in actual),[1]*9+[2,3,4])
        self.assertEqual(sorted(i for g in actual for i,w,t in g[3]),list(range(18)))
        for v,edges,steps,ms in actual:
            for i,w,t in ms:
                p=plans()[i]
                self.assertEqual(t,p.stabilizer)
                self.assertEqual(sum(w)+p.multiplicity,5)
                orig={(min(u,x),max(u,x)):a for x,cs in p.steps for u,a in cs}
                match=False
                for perm in itertools.permutations(range(v)):
                    if {perm[p.root[0]],perm[p.root[1]]}!={0,1}:
                        continue
                    mapped={tuple(sorted((perm[u],perm[x]))):a for (u,x),a in orig.items()}
                    match|=mapped==dict(zip(edges,w))
                self.assertTrue(match)
            bound={0,1}
            checked=[]
            for x,cs in steps:
                self.assertNotIn(x,bound)
                self.assertTrue(cs)
                for u,pos in cs:
                    self.assertIn(u,bound)
                    self.assertEqual(edges[pos],tuple(sorted((u,x))))
                    checked.append(pos)
                bound.add(x)
            self.assertEqual(sorted(checked),list(range(len(edges))))

    def test_exhaustive_small_and_random(self):
        opts=(None,(0,1),(0,2),(1,2))
        states=list(itertools.product(opts,repeat=3))
        for old in states:
            for new in states:
                engines=[cls() for cls in (WeightedK5Delta,GroupedK5Delta,FactorizedK5Delta)]
                self.compare(engines,{3:(0,1),4:(0,2),**dict(enumerate(old))})
                self.compare(engines,dict(enumerate(new)))
        rng=random.Random(20261214)
        opts=[None]+list(itertools.combinations(range(6),2))
        engines=[cls() for cls in (WeightedK5Delta,)+VARIANTS]
        for _ in range(400):
            self.compare(engines,{i:rng.choice(opts) for i in
                         rng.sample(range(11),rng.randrange(7))})

    def test_independent_margin_dp_sparse_repeated_and_bigint(self):
        rng=random.Random(12014)
        left=((0,1),(0,2),(1,2),(2,3))
        right=((10,11),(10,12),(11,12),(12,13))
        for _ in range(50):
            cells={(g,h):n for g in left for h in right if (n:=rng.randrange(4))}
            self.assertEqual(_margin5(cells,lambda _:None),census(cells))
        cells={(g,h):1 for g in left for h in right}
        cells[left[0],right[0]]=10**9
        expected=census(cells)
        self.assertGreater(expected,2**64)
        self.assertEqual(_margin5(cells,lambda _:None),expected)
        # Equality of coordinate labels does not imply diagonal membership
        # of an off-diagonal cell; use a sparse overlapping projection.
        cells={(g,h):2 for g in left for h in left if g!=h}
        self.assertEqual(_margin5(cells,lambda _:None),census(cells))

    def test_all_move_and_mixed_strata_dispatch(self):
        for name,setup,trace in cases():
            if name not in ("positive_16_cells","positive_25_cells"):
                continue
            expected,target=reference(setup,trace)
            engines=[cls() for cls in VARIANTS]
            for i,edits in enumerate(setup+trace):
                for e in engines:
                    r=e.apply(edits)
                    self.assertEqual(r.status,"COMPLETE",r)
                    self.assertEqual(vars(r.rows[0]),expected[i])
            for e in engines:
                self.assertEqual(e.snapshot(),(target[0],{5:target[1]}))
        # Mixed J1..J5: old/new motifs on a shared coordinate universe,
        # with >=12 off-diagonal cells and retained unchanged owners.
        supports=((0,1),(0,2),(1,2),(2,3))
        cells=[(g,h) for g in supports for h in supports if g!=h]
        old={i:g for i,(g,h) in enumerate(cells)}
        old.update({100+i:g for i,g in enumerate(supports)})
        edits={i:h for i,(g,h) in enumerate(cells)}
        engines=[cls() for cls in (WeightedK5Delta,)+VARIANTS]
        self.compare(engines,old)
        self.compare(engines,edits)

    def test_zero_and_stale_union_gates(self):
        e=FactorizedK5Delta()
        r=e.apply({i:(0,1) for i in range(5)})
        self.assertEqual(r.rows[0].after,1)
        self.assertEqual((r.work.plans,r.work.probes,r.work.orientations),(0,0,0))
        # Raw born/old union contains inactive entries; direct isolation
        # is deliberately conservative, and root multiplicity changes
        # must not suppress pendant doubled edges.
        engines=[cls() for cls in (WeightedK5Delta,)+VARIANTS]
        self.compare(engines,{0:(0,1),1:(0,1),2:(1,2),3:(1,2),4:(1,3)})
        self.compare(engines,{4:(1,2),0:(3,4),2:(3,4)})
        self.compare(engines,{0:(0,1),2:(1,2),4:(1,3)})
        e=FactorizedK5Delta()
        e.apply({i:(0,i+1) for i in range(64)})
        r=e.apply({i:(100,101+i) for i in range(64)},
                  K5Budget(plans=0,probes=0,orientations=0,bindings=0,
                           embeddings=0,prefixes=0,completions=0,candidates=0,terms=0))
        self.assertEqual(r.status,"COMPLETE",r)
        self.assertTrue(r.work.zero_common)

    def test_all_live_caps_retry(self):
        seed={i:g for i,g in enumerate([(0,1)]*3+[(0,2)]*3+
                [(1,2)]*3+[(0,3)]*2+[(1,3)]*2+[(2,3)]*2)}
        edits={0:(0,2),3:(1,2),6:(0,1),9:(1,3),11:None,20:(2,3)}
        for cls in VARIANTS:
            a,b=cls(),cls()
            self.assertEqual(a.apply(seed),b.apply(seed))
            full=b.apply(edits)
            self.assertEqual(full.status,"COMPLETE",full)
            caps={key:getattr(full.work,key) for key in CAPS}
            self.assertTrue(all(caps.values()),(cls,caps))
            saved=raw(a)
            for key,limit in caps.items():
                for cap in {0,limit-1}:
                    r=a.apply(edits,K5Budget(**{key:cap}))
                    self.assertEqual((r.status,r.reason,r.rows),("UNKNOWN",key,None))
                    self.assertEqual(getattr(r.work,key),cap)
                    self.assertEqual(raw(a),saved)
            self.assertEqual(a.apply(edits,K5Budget(**caps)),full)
            self.assertEqual(raw(a),raw(b))
            self.assertEqual(a.apply({},K5Budget(**dict.fromkeys(CAPS,0))).status,"COMPLETE")

    def test_margin_cap_retry(self):
        name,setup,trace=next(c for c in cases() if c[0]=="positive_25_cells")
        a,b=FactorizedK5Delta(),FactorizedK5Delta()
        for edits in setup:
            a.apply(edits);b.apply(edits)
        full=b.apply(trace[0])
        self.assertEqual(full.status,"COMPLETE",full)
        saved=raw(a)
        for key in ("prefixes","completions","candidates","coefficients","terms"):
            cap=getattr(full.work,key)
            self.assertGreater(cap,0)
            for limit in {0,cap-1}:
                r=a.apply(trace[0],K5Budget(**{key:limit}))
                self.assertEqual((r.status,r.reason,r.rows),("UNKNOWN",key,None))
                self.assertEqual(raw(a),saved)
        self.assertEqual(a.apply(trace[0],K5Budget(**{key:getattr(full.work,key) for key in CAPS})),full)
        self.assertEqual(raw(a),raw(b))


if __name__=="__main__":
    unittest.main()
