"""Literal ID oracle, all six move strata and K6 shared-cap refusal."""
import itertools
import random
import unittest
from math import comb

from app_gio02b1_factorized import CountRow
from app_gio02c1b_fused import LazyFusedCountDelta
from app_gio02c2e4_benchmark import qualifies
from app_gio02c2e5c_churn import (
    WeightedK6Delta,SmallestWeightedK6Delta,GatedWeightedK6Delta,
    GatedSmallestWeightedK6Delta,K6BatchBudget,diagonal_ball6)
from test_app_gio02b1_factorized import final_state
from test_app_gio02b2_components import literal_rows
from test_app_gio02c2c_weighted import assert_index
from test_app_gio02c2e4_churn import raw,CAPS

METHODS=(WeightedK6Delta,SmallestWeightedK6Delta,
         GatedWeightedK6Delta,GatedSmallestWeightedK6Delta)


def literal_strata(old,new):
    result=[0]*6
    for ids in itertools.combinations(sorted(old.keys()&new.keys()),6):
        j=sum(old[i]!=new[i] for i in ids)
        if j and qualifies([tuple(old[i]) for i in ids]) and qualifies([tuple(new[i]) for i in ids]):
            result[j-1]+=1
    return tuple(result)


class K6ChurnTests(unittest.TestCase):
    def compare(self,engines,edits,generic=None):
        old=engines[0].snapshot()[0]
        new=final_state(old,edits)
        rows=literal_rows(old,new,(6,))
        u={i:g for i,g in old.items() if new.get(i)==g}
        untouched=literal_rows({},u,(6,))[0].after
        common=literal_strata(old,new)
        results=[]
        for e in engines:
            r=e.apply(edits)
            self.assertEqual((r.status,r.rows),("COMPLETE",rows),r)
            self.assertEqual(e.snapshot(),(new,{6:rows[0].after}))
            self.assertEqual((r.work.old_affected,r.work.new_affected,r.work.common_by_stratum),
                             (rows[0].before-untouched,rows[0].after-untouched,common))
            self.assertEqual(sum(common),rows[0].preserved-untouched)
            assert_index(self,e)
            if r.work.zero_common:
                for key in ("ball_probes","ball_types","prefixes","completions","candidates","terms"):
                    self.assertEqual(getattr(r.work,key),0)
            results.append(r)
        if generic is not None:
            b=generic.apply(edits)
            self.assertEqual((b.status,b.rows),("COMPLETE",rows),b)
            self.assertEqual(generic.snapshot(),engines[0].snapshot())
        return results

    def test_exhaustive_small_and_seeded(self):
        opts=(None,(0,1),(0,2),(1,2))
        states=list(itertools.product(opts,repeat=3))
        for old in states:
            for new in states:
                engines=[WeightedK6Delta(),SmallestWeightedK6Delta()]
                self.compare(engines,{3:(0,1),4:(0,2),5:(1,2),**dict(enumerate(old))})
                self.compare(engines,dict(enumerate(new)))
        rng=random.Random(20261216)
        opts=[None]+list(itertools.combinations(range(6),2))
        ids=list(range(11))+[2**128]
        engines=[cls() for cls in METHODS]
        generic=LazyFusedCountDelta((6,),max_rank=2)
        for _ in range(400):
            self.compare(engines,{i:rng.choice(opts) for i in
                         rng.sample(ids,rng.randrange(7))},generic)

    def test_every_stratum_and_disjoint_bridge(self):
        for j in range(1,7):
            engines=[cls() for cls in METHODS]
            seed={i:(0,1) for i in range(6)}
            if j==1:
                seed={i:g for i,g in enumerate([(0,1)]*3+[(0,2)]*2+[(1,2)])}
                edits={0:(0,2)}
            elif j==5:
                edits={i:(0,2) if i<3 else (1,2) for i in range(5)}
            elif j==6:
                edits={i:(2,3) for i in range(6)}
            else:
                edits={i:(0,2) for i in range(j)}
            self.compare(engines,seed)
            r=self.compare(engines,edits)[0]
            self.assertEqual(r.rows,(CountRow(6,1,1,0,0,1),))
            self.assertEqual(r.work.strata,(j,))
            self.assertEqual(r.work.common_by_stratum,tuple(int(i==j) for i in range(1,7)))
        es=[cls() for cls in METHODS]
        self.compare(es,{0:(0,1),1:(0,1),2:(2,3),3:(2,3),4:(2,3),5:(0,2)})
        self.assertEqual(self.compare(es,{5:(1,3)})[0].rows[0].preserved,1)

    def test_same_capacity_replacement_and_one_sided_zero(self):
        es=[cls() for cls in METHODS]
        self.compare(es,{i:(0,1) for i in range(6)})
        r=self.compare(es,{0:None,6:(0,1)})[0]
        self.assertEqual(r.rows,(CountRow(6,1,1,1,1,0),))
        self.assertEqual(r.work.common_by_stratum,(0,)*6)
        self.assertFalse(r.work.zero_common)
        # One effective move destroys the only motif, then recreates it.
        for edit,expected in (({1:(0,2)},(1,0)),({1:(0,1)},(0,1))):
            r=self.compare(es,edit)[0]
            self.assertTrue(r.work.zero_common)
            self.assertEqual((r.work.old_affected,r.work.new_affected),expected)

    def test_every_cap_and_retry(self):
        seed={i:g for i,g in enumerate([(0,1)]*3+[(0,2)]*3+
                [(1,2)]*3+[(0,3)]*2+[(1,3)]*2+[(2,3)]*2)}
        edits={0:(0,2),3:(1,2),6:(0,1),9:(1,3),11:None,20:(2,3)}
        for cls in METHODS:
            a,b=cls(),cls()
            self.assertEqual(a.apply(seed),b.apply(seed))
            full=b.apply(edits)
            self.assertEqual(full.status,"COMPLETE",full)
            caps={key:getattr(full.work,key) for key in CAPS}
            self.assertTrue(all(caps.values()),(cls,caps))
            saved=raw(a)
            for key,limit in caps.items():
                for cap in {0,limit-1}:
                    r=a.apply(edits,K6BatchBudget(**{key:cap}))
                    self.assertEqual((r.status,r.reason,r.rows),("UNKNOWN",key,None))
                    self.assertEqual(getattr(r.work,key),cap)
                    self.assertIsNone(r.work.common_by_stratum)
                    self.assertEqual(raw(a),saved)
            self.assertEqual(a.apply(edits,K6BatchBudget(**caps)),full)
            self.assertEqual(raw(a),raw(b))
            r=a.apply({},K6BatchBudget(**dict.fromkeys(CAPS,0)))
            self.assertEqual(r.status,"COMPLETE")
            self.assertEqual(r.rows[0].preserved,r.rows[0].after)
            saved=raw(a)
            for bad in ({0:(0,)},{0:(1,1)},{0:(0,1,2)},{False:(0,1)},{0:(-1,2)}):
                with self.assertRaises(ValueError):
                    a.apply(bad)
                self.assertEqual(raw(a),saved)
        with self.assertRaises(ValueError):
            K6BatchBudget(prefixes=-1)

    def test_background_bigint_and_radius(self):
        seed={0:(0,1),1:(0,1),2:(2,3),3:(2,3),4:(2,3),5:(0,2)}
        def run(background):
            e=WeightedK6Delta()
            for start in range(0,background,64):
                self.assertEqual(e.apply({100+i:(100+2*i,101+2*i) for i in
                           range(start,min(background,start+64))}).status,"COMPLETE")
            e.apply(seed)
            return e.apply({5:(1,3)})
        self.assertEqual(run(0),run(2048))
        e=WeightedK6Delta()
        n=10000
        for start in range(0,n,64):
            self.assertEqual(e.apply({i:(0,1) for i in range(start,min(n,start+64))}).status,"COMPLETE")
        self.assertEqual(e.counts()[6],comb(n,6))
        self.assertGreater(comb(n,6),2**64)
        r=e.apply({i:(2,3) for i in range(6)})
        self.assertEqual(r.rows[0].preserved,comb(n-6,6)+1)
        self.assertEqual(r.rows[0].created,0)
        assert_index(self,e)
        adj={v:{w for w in (v-1,v+1) if 0<=w<=7} for v in range(8)}
        self.assertIn((5,6),diagonal_ball6((0,1),adj,lambda _:1,lambda _:None))
        self.assertNotIn((6,7),diagonal_ball6((0,1),adj,lambda _:1,lambda _:None))

    def test_zero_and_ball_free_positive(self):
        e=WeightedK6Delta()
        e.apply({i:(0,i+1) for i in range(64)})
        r=e.apply({i:(100,101+i) for i in range(64)},K6BatchBudget(
            plans=0,probes=0,orientations=0,bindings=0,embeddings=0,
            ball_probes=0,ball_types=0,prefixes=0,completions=0,candidates=0,terms=0))
        self.assertEqual(r.status,"COMPLETE",r)
        self.assertTrue(r.work.zero_common)
        e=WeightedK6Delta()
        e.apply({i:(0,1) for i in range(6)})
        r=e.apply({i:(2,3) for i in range(6)},K6BatchBudget(ball_probes=0,ball_types=0))
        self.assertEqual(r.rows,(CountRow(6,1,1,0,0,1),))
        self.assertEqual(r.work.common_by_stratum,(0,0,0,0,0,1))

    def test_positive_large_transition_table_and_remote_diagonal(self):
        a=((0,1),(1,2),(2,3),(3,4),(0,4))
        b=tuple(tuple(v+10 for v in g) for g in a)
        old={5*i+j:g for i,g in enumerate(a) for j in range(5)}
        new={5*i+j:h for i,g in enumerate(a) for j,h in enumerate(b)}
        e=WeightedK6Delta()
        self.assertEqual(e.apply(old).status,"COMPLETE")
        saved=raw(e)
        refusal=e.apply(new,K6BatchBudget(prefixes=100))
        self.assertEqual((refusal.status,refusal.reason,refusal.rows),("UNKNOWN","prefixes",None))
        self.assertEqual(raw(e),saved)
        r=e.apply(new)
        self.assertEqual(r.status,"COMPLETE",r)
        self.assertEqual(r.rows,literal_rows(final_state({},old),final_state({},new),(6,)))
        self.assertEqual(r.work.common_by_stratum,literal_strata(final_state({},old),final_state({},new)))
        self.assertEqual(r.work.move_cells,25)
        a=((0,1),(1,2),(2,3),(3,4),(4,5),(0,5))
        es=[cls() for cls in METHODS]
        self.compare(es,{i:g for i,g in enumerate(a)})
        r=self.compare(es,{0:a[1],1:a[0]})[0]
        self.assertEqual(r.rows[0].preserved,1)
        self.assertGreater(r.work.ball_types,0)


if __name__=="__main__":
    unittest.main()
