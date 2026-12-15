"""K6 shared joins: structural, arithmetic, metering and refusal gates."""
import itertools
import random
import unittest
from collections import Counter
from math import comb

from app_gio02c2e1_catalog import catalog,weighted_counts,rooted_delta
from app_gio02c2e3_rooted import RootBudget
from app_gio02c2e5a_rooted import plans6,GatedRootedK6
from app_gio02c2e5b_grouped import (
    skeletons6,grouped_delta,GatedSmallestK6,GroupedFirstK6,
    GroupedSmallestK6,MaskFirstK6,MaskSmallestK6)
from app_gio02c2e4_churn import _Adj,_Capacity
from test_app_gio02c2e1_catalog import literal
from test_app_gio02c2e5a_rooted import raw,budget,CAPS

METHODS=(GatedRootedK6,GatedSmallestK6,GroupedFirstK6,
         GroupedSmallestK6,MaskFirstK6,MaskSmallestK6)


class GroupedK6Tests(unittest.TestCase):
    def compare(self,engines,e,n,literal_check=False):
        old,before=engines[0].snapshot()
        target={**old,e:n}
        if not n:
            target.pop(e)
        expected=weighted_counts(target,6)
        delta=rooted_delta(old,6,e,n)
        if literal_check:
            self.assertEqual(expected,literal(target,6))
        self.assertEqual(tuple(a+b for a,b in zip(before,delta)),expected)
        results=[]
        index={}
        for u,v in target:
            index.setdefault(u,set()).add(v)
            index.setdefault(v,set()).add(u)
        for engine in engines:
            r=engine.assign(e,n)
            self.assertEqual((r.status,r.before,r.after,r.delta),
                             ("COMPLETE",before,expected,delta))
            self.assertEqual(engine.snapshot(),(target,expected))
            self.assertEqual(engine._adj,index)
            results.append(r)
        self.assertEqual(results[2],results[4])
        self.assertEqual(results[3],results[5])
        for a,b in ((0,1),(2,3),(4,5)):
            self.assertLessEqual(results[b].work.probes,results[a].work.probes)
            for key in ("plans","orientations","bindings","embeddings"):
                self.assertEqual(getattr(results[a].work,key),getattr(results[b].work,key))
        return results

    def test_partition_and_masks(self):
        gs=skeletons6()
        self.assertEqual(Counter(len(g.monomials) for g in gs),
                         {1:20,2:2,3:5,4:1,5:1,6:1,7:1})
        self.assertEqual(sorted(i for g in gs for i,w,t in g.monomials),list(range(61)))
        for g in gs:
            bound={0,1}
            checked=[]
            for v,cs in g.steps:
                self.assertNotIn(v,bound)
                self.assertTrue(cs)
                self.assertEqual({u for u,pos in cs},
                    {u for u in bound if tuple(sorted((u,v))) in g.edges})
                for u,pos in cs:
                    self.assertEqual(g.edges[pos],tuple(sorted((u,v))))
                    checked.append(pos)
                bound.add(v)
            self.assertEqual(bound,set(range(g.vertices)))
            self.assertEqual(sorted(checked),list(range(len(g.edges))))
            for i,w,t in g.monomials:
                p=plans6()[i]
                self.assertEqual((p.vertices,p.stabilizer),(g.vertices,t))
                self.assertEqual(sum(w)+p.multiplicity,6)
                orig={(u,v):a for u,v,a in catalog(6)[p.pattern].edges if (u,v)!=p.root}
                self.assertTrue(any(
                    {perm[p.root[0]],perm[p.root[1]]}=={0,1} and
                    {tuple(sorted((perm[u],perm[v]))):a for (u,v),a in orig.items()}==dict(zip(g.edges,w))
                    for perm in itertools.permutations(range(g.vertices))))
            for pos,row in enumerate(g.masks):
                self.assertEqual(len(row),7)
                for n,mask in enumerate(row):
                    self.assertEqual([j for j in range(len(g.monomials)) if mask&(1<<j)],
                        [j for j,(_,w,_) in enumerate(g.monomials) if w[pos]<=n])
                self.assertEqual(row[-1],(1<<len(g.monomials))-1)

    def test_every_pattern_and_support(self):
        for i,p in enumerate(catalog(6)):
            es=[cls() for cls in METHODS]
            for u,v,n in p.edges:
                self.compare(es,(u,v),n,True)
            self.assertEqual(es[0].snapshot()[1],tuple(int(i==j) for j in range(26)))
            for u,v,n in p.edges:
                self.assertEqual(sum(self.compare(es,(u,v),n-1,True)[0].after),0)
                self.compare(es,(u,v),n,True)

    def test_seeded_mixed_and_large_weights(self):
        rng=random.Random(20261215)
        es=[cls() for cls in METHODS]
        edges=tuple(itertools.combinations(range(6),2))
        for _ in range(100):
            self.compare(es,rng.choice(edges),rng.randrange(5))
        es=[cls() for cls in METHODS]
        self.compare(es,(0,1),10**9)
        self.compare(es,(0,2**128),10**9)
        self.compare(es,(1,2**128),10**9)
        r=self.compare(es,(0,1),10**9+1)[-1]
        self.assertGreater(sum(r.after),2**64)
        self.assertGreater(sum(r.delta),0)
        self.compare(es,(0,1),0)

    def test_every_live_cap_and_retry(self):
        for cls in METHODS[2:]:
            a,b=cls(),cls()
            for e in itertools.combinations(range(5),2):
                self.assertEqual(a.assign(e,2),b.assign(e,2))
            full=b.assign((0,1),3)
            self.assertEqual(full.status,"COMPLETE")
            caps={key:getattr(full.work,key) for key in CAPS}
            self.assertTrue(all(caps.values()),caps)
            saved=raw(a)
            for key,n in caps.items():
                for limit in {0,n-1}:
                    r=a.assign((0,1),3,budget(**{key:limit}))
                    self.assertEqual((r.status,r.reason,r.before,r.after,r.delta),
                                     ("UNKNOWN",key,None,None,None))
                    self.assertEqual(getattr(r.work,key),limit)
                    self.assertEqual(raw(a),saved)
            self.assertEqual(a.assign((0,1),3,budget(**caps)),full)
            self.assertEqual(raw(a),raw(b))
            self.assertEqual(a.assign((0,1),3,budget(**dict.fromkeys(CAPS,0))).delta,(0,)*26)
            for e,n in (((0,0),1),((1,0),1),((0,1),-1),((False,1),1),((0,1),True)):
                saved=raw(a)
                with self.assertRaises(ValueError):
                    a.assign(e,n)
                self.assertEqual(raw(a),saved)

    def test_staged_superset_kernel(self):
        # Old capacity index with extinct entries and a future birth not yet live.
        base={(0,1):2,(0,2):2,(1,2):2,(2,3):2}
        adj={}
        for u,v in base:
            adj.setdefault(u,set()).add(v)
            adj.setdefault(v,set()).add(u)
        born={0:{3},3:{0,1},1:{3}}
        overlay=_Adj(adj,born)
        stage={(0,1):0,(0,3):2,(1,3):0}
        counts=_Capacity(base,stage)
        state={e:counts.get(e) for e in base.keys()|stage.keys() if counts.get(e)}
        for e,n in (((0,1),3),((1,2),0),((1,3),2),((0,3),1)):
            bounds=tuple(len(overlay.get(u))-int(v in set(overlay.get(u))) for u,v in (e,e[::-1]))
            expected=rooted_delta(state,6,e,n)
            for smallest,bitmask in itertools.product((False,True),repeat=2):
                out=[0]*26
                grouped_delta(e,n,counts.get(e),counts,overlay,bounds,out,
                              lambda _:None,smallest=smallest,bitmask=bitmask)
                self.assertEqual(tuple(out),expected)

    def test_unrelated_background_and_skew(self):
        def run(background):
            e=MaskSmallestK6()
            for support in itertools.combinations(range(5),2):
                self.assertEqual(e.assign(support,2).status,"COMPLETE")
            for i in range(background):
                self.assertEqual(e.assign((100+2*i,101+2*i),1).status,"COMPLETE")
            return e.assign((0,1),3)
        self.assertEqual(run(0),run(2048))
        a,b=MaskFirstK6(),MaskSmallestK6()
        for e in itertools.combinations(range(5),2):
            a.assign(e,2);b.assign(e,2)
        for v in range(10,74):
            a.assign((0,v),1);b.assign((0,v),1)
        x,y=a.assign((0,1),3),b.assign((0,1),3)
        self.assertEqual((x.status,x.delta,x.after),(y.status,y.delta,y.after))
        self.assertEqual(x.status,"COMPLETE")
        self.assertLess(y.work.probes,x.work.probes)


if __name__=="__main__":
    unittest.main()
