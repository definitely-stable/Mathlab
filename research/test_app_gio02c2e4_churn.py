"""Independent literal owner-set oracle and K5 transaction boundaries."""
import itertools
import random
import unittest
from copy import deepcopy
from math import comb

from app_gio02c2e4_churn import WeightedK5Delta,SmallestWeightedK5Delta,K5Budget
from app_gio02c1b_fused import LazyFusedCountDelta
from app_gio02b1_factorized import CountRow
from test_app_gio02b2_components import literal_rows
from test_app_gio02b1_factorized import final_state
from test_app_gio02c2c_weighted import assert_index

CAPS=tuple(K5Budget.__dataclass_fields__)
METHODS=(WeightedK5Delta,SmallestWeightedK5Delta)


def raw(e):
    return e.snapshot(),dict(e._groups),deepcopy(e._coords)


class K5Tests(unittest.TestCase):
    def compare(self,engines,edits,baseline=None):
        old=engines[0].snapshot()[0]
        new=final_state(old,edits)
        rows=literal_rows(old,new,(5,))
        results=[]
        for e in engines:
            r=e.apply(edits)
            self.assertEqual((r.status,r.rows),("COMPLETE",rows),r)
            self.assertEqual(e.snapshot(),(new,{5:rows[0].after}))
            assert_index(self,e)
            if r.work.zero_common:
                for key in ("ball_probes","ball_types","prefixes","completions","candidates","terms"):
                    self.assertEqual(getattr(r.work,key),0)
            results.append(r)
        if baseline is not None:
            b=baseline.apply(edits)
            self.assertEqual(b.status,"COMPLETE",b)
            self.assertEqual(b.rows,rows)
        return results

    def test_exhaustive_small_and_seeded(self):
        opts=(None,(0,1),(0,2),(1,2))
        states=list(itertools.product(opts,repeat=3))
        for old in states:
            for new in states:
                engines=[cls() for cls in METHODS]
                self.compare(engines,{3:(0,1),4:(0,2),**dict(enumerate(old))})
                self.compare(engines,dict(enumerate(new)))
        rng=random.Random(20261213)
        opts=[None]+list(itertools.combinations(range(6),2))
        ids=list(range(10))+[2**128]
        engines=[cls() for cls in METHODS]
        generic=LazyFusedCountDelta((5,),max_rank=2)
        for _ in range(500):
            self.compare(engines,{i:rng.choice(opts) for i in
                         rng.sample(ids,rng.randrange(7))},generic)

    def test_every_move_stratum_and_disjoint_bridge(self):
        # Same five original IDs, one through five effective moves.
        old={i:(0,1) for i in range(5)}
        for j in range(1,6):
            engines=[cls() for cls in METHODS]
            self.compare(engines,old)
            # j=1,2,3 require a connected leafless mixed support graph.
            if j==1:
                seed={0:(0,2),1:(0,1),2:(0,1),3:(1,2),4:(0,2)}
                self.compare(engines,seed)
                edits={0:(0,1)}
            elif j==4:
                seed={0:(0,1),1:(0,1),2:(0,2),3:(1,2),4:(0,1)}
                self.compare(engines,seed)
                edits={0:(0,2),1:(1,2),2:(0,1),3:(0,1)}
            else:
                edits={i:(0,2) for i in range(j)}
            r=self.compare(engines,edits)[0]
            self.assertEqual(r.rows,(CountRow(5,1,1,0,0,1),))
            self.assertEqual(r.work.strata,(j,))
        engines=[cls() for cls in METHODS]
        self.compare(engines,{0:(0,1),1:(0,1),2:(2,3),3:(2,3),4:(0,2)})
        self.assertEqual(self.compare(engines,{4:(1,3)})[0].rows[0].preserved,1)

    def test_identity_churn_despite_same_capacities(self):
        engines=[cls() for cls in METHODS]
        self.compare(engines,{i:(0,1) for i in range(5)})
        r=self.compare(engines,{0:None,5:(0,1)})[0]
        self.assertEqual(r.rows,(CountRow(5,1,1,1,1,0),))
        self.assertFalse(r.work.zero_common)
        self.assertEqual(r.work.strata,())
        self.compare(engines,{0:(0,2),1:(0,2),2:(1,2)})
        self.compare(engines,{0:(1,2),1:None,2:(0,2),6:(0,1)})

    def test_budget_boundaries_and_full_retry(self):
        # Dense core and mixed changed/unchanged owners: every cap live.
        seed={i:g for i,g in enumerate([(0,1)]*3+[(0,2)]*3+
                [(1,2)]*3+[(0,3)]*2+[(1,3)]*2+[(2,3)]*2)}
        edits={0:(0,2),3:(1,2),6:(0,1),9:(1,3),11:None,20:(2,3)}
        for cls in METHODS:
            a,b=cls(),cls()
            self.assertEqual(a.apply(seed),b.apply(seed))
            full=b.apply(edits)
            self.assertEqual(full.status,"COMPLETE",full)
            caps={key:getattr(full.work,key) for key in CAPS}
            self.assertTrue(all(caps.values()),caps)
            saved=raw(a)
            for key,limit in caps.items():
                for cap in {0,limit-1}:
                    r=a.apply(edits,K5Budget(**{key:cap}))
                    self.assertEqual((r.status,r.reason,r.rows),("UNKNOWN",key,None))
                    self.assertEqual(getattr(r.work,key),cap)
                    self.assertEqual(raw(a),saved)
            self.assertEqual(a.apply(edits,K5Budget(**caps)),full)
            self.assertEqual(raw(a),raw(b))
            r=a.apply({},K5Budget(**dict.fromkeys(CAPS,0)))
            self.assertEqual(r.status,"COMPLETE")
            self.assertEqual(r.rows[0].before,r.rows[0].after)
            saved=raw(a)
            for bad in ({0:(0,)},{0:(1,1)},{0:(0,1,2)},{False:(0,1)},{0:(-1,2)}):
                with self.assertRaises(ValueError):
                    a.apply(bad)
                self.assertEqual(raw(a),saved)

    def test_background_and_large_multiplicity(self):
        seed={0:(0,1),1:(0,1),2:(2,3),3:(2,3),4:(0,2)}
        def run(background):
            e=WeightedK5Delta()
            for start in range(0,background,64):
                r=e.apply({100+i:(100+2*i,101+2*i) for i in
                           range(start,min(background,start+64))})
                self.assertEqual(r.status,"COMPLETE")
            e.apply(seed)
            return e.apply({4:(1,3)})
        self.assertEqual(run(0),run(2048))
        e=WeightedK5Delta()
        n=10000
        for start in range(0,n,64):
            r=e.apply({i:(0,1) for i in range(start,min(n,start+64))})
            self.assertEqual(r.status,"COMPLETE")
        self.assertEqual(e.counts()[5],comb(n,5))
        r=e.apply({i:(2,3) for i in range(5)})
        self.assertEqual(r.rows[0].preserved,comb(n-5,5)+1)
        self.assertEqual(r.rows[0].created,0)
        assert_index(self,e)

    def test_zero_and_ball_free_positive_last_completion(self):
        e=WeightedK5Delta()
        e.apply({i:(0,i+1) for i in range(64)})
        r=e.apply({i:(100,101+i) for i in range(64)},
                  K5Budget(ball_probes=0,ball_types=0,prefixes=0,
                           completions=0,candidates=0,terms=0))
        self.assertEqual(r.status,"COMPLETE",r)
        self.assertTrue(r.work.zero_common)
        e=WeightedK5Delta()
        e.apply({i:(0,1) for i in range(5)})
        r=e.apply({i:(2,3) for i in range(5)},K5Budget(ball_probes=0,ball_types=0))
        self.assertEqual(r.rows,(CountRow(5,1,1,0,0,1),))
        self.assertGreater(r.work.terms,0)

    def test_more_than_16_local_cells_and_radius(self):
        # Positive 25-cell transition table between two five-cycles.
        a=((0,1),(1,2),(2,3),(3,4),(0,4))
        b=tuple(tuple(v+10 for v in g) for g in a)
        old={5*i+j:g for i,g in enumerate(a) for j in range(5)}
        new={5*i+j:h for i,g in enumerate(a) for j,h in enumerate(b)}
        e=WeightedK5Delta()
        self.assertEqual(e.apply(old).status,"COMPLETE")
        r=e.apply(new)
        self.assertEqual(r.status,"COMPLETE",r)
        self.assertEqual(r.rows,literal_rows(final_state({},old),final_state({},new),(5,)))
        self.assertEqual(r.work.move_cells,25)
        # One move closes old and new cycles; the common ball must
        # reach supports remote from the first moved cell.
        engines=[cls() for cls in METHODS]
        # A nontrivial relabel of the endpoints of two cycle edges.
        self.compare(engines,{i:g for i,g in enumerate(a)})
        r=self.compare(engines,{0:a[1],1:a[0]})[0]
        self.assertEqual(r.rows[0].preserved,1)
        self.assertGreater(r.work.ball_types,0)


if __name__=="__main__":
    unittest.main()
