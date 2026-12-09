"""Exhaustive independent partition oracle and exact worker controls."""
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import json
import unittest

from frontier_c3_weighted_shards import minimax, greedy, schedule, MAX_N, H, PAIR_CAP, PLAN_CAP
from frontier_c3_weighted_shards_hosted import hosted1088, load_candidate, plain
from frontier_c3_w38_shard import native, aggregate, compile_native, inputs, counts, digest
from frontier_c3_incremental import assignment_text
from frontier_c3_compressed_index import geometry_text
from frontier_c3_transversal import DOUBLE_D6

GOOD=(1,0,0,0,0,1,0,0,0,0,0)


def brute(w,k):
    best=None
    for cuts in combinations(range(1,len(w)),k-1):
        p=(0,)+cuts+(len(w),)
        v=max(sum(w[a:b]) for a,b in zip(p,p[1:]))
        best=v if best is None else min(best,v)
    return best


class FrontierC3Weighted(unittest.TestCase):
    def test_exhaustive_minimax(self):
        for n in range(1,7):
            for w in product(range(3),repeat=n):
                for k in range(1,n+1):
                    R,opt=minimax(w,k)
                    self.assertEqual(opt,brute(w,k))
                    self.assertEqual(len(R),k)
                    self.assertEqual(max(sum(w[a:b]) for a,b in R),opt)
                    self.assertEqual(tuple(i for a,b in R for i in range(a,b)),tuple(range(n)))

    def test_skew_and_zero(self):
        w=(100,100,100,1,1,1)
        R,opt=minimax(w,2)
        self.assertEqual(opt,200)
        self.assertLess(opt,300)
        self.assertEqual(minimax((0,0,0,0),3)[1],0)
        self.assertIsNone(greedy((9,1),8))
        for w,k in (((),1),((1,-1),1),((1,True),1),((1,),0),((1,),2)):
            with self.assertRaises(ValueError): minimax(w,k)

    def test_native_aggregate_matches_plan(self):
        geo="11 20\n"+"".join(" ".join(map(str,s))+"\n" for s in DOUBLE_D6)
        p=schedule(geo,GOOD)
        self.assertEqual(p["status"],"PLAN_FEASIBLE")
        self.assertLessEqual(p["optimal_max_sums"],p["equal_max_sums"])
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            z=[native(exe,geo,GOOD,work,*span,pair_cap=PAIR_CAP,plan_cap=PLAN_CAP,max_n=MAX_N)
               for span in p["ranges"]]
            q=aggregate(geo,GOOD,z,ranges=p["ranges"],pair_cap=PAIR_CAP,plan_cap=PLAN_CAP,max_n=MAX_N)
            self.assertEqual(q["checked"],(11,55,165))
            self.assertEqual(q["max_shard_sums"],p["optimal_max_sums"])
            with self.assertRaises(ArithmeticError):
                aggregate(geo,GOOD,z[:1],ranges=p["ranges"],pair_cap=PAIR_CAP,plan_cap=PLAN_CAP,max_n=MAX_N)

    def test_frozen_actual_optimum_and_envelope(self):
        g,A,c=hosted1088()
        geo=geometry_text(g,range(len(A)))
        p=schedule(geo,A)
        self.assertEqual(p["optimal_max_sums"],107495032)
        self.assertEqual(p["equal_max_sums"],107495032)
        self.assertEqual(p["max_bucket_keys"],343998)
        self.assertEqual(p["ranges"],((0,312),(312,625)))
        self.assertEqual(counts(MAX_N),(1152,662976,254140800))
        I=A+(0,)*(MAX_N-len(A))
        q=geometry_text(g,range(MAX_N))
        with self.assertRaises(ValueError): inputs(q,I,H)
        self.assertEqual(inputs(q,I,H,max_n=MAX_N)[0],1152)
        with self.assertRaises(ValueError): inputs(q,I,H,max_n=1153)

    def test_candidate_schedule_tampering(self):
        g,A,_=hosted1088()
        I=A+(0,)*(MAX_N-len(A))
        geo=geometry_text(g,range(MAX_N))
        p=schedule(geo,I)
        c=dict(status="COMPLETE",qualification="UNVERIFIED_CANDIDATE",target=MAX_N,
               indices=I,old_checked=counts(len(A)),anchor_assignment_sha256=digest(assignment_text(A)),
               plan=p,search=None)
        with TemporaryDirectory() as work:
            path=Path(work)/"candidate.json"
            path.write_text(json.dumps(c))
            if p["status"]=="PLAN_FEASIBLE":
                _,_,J,_=load_candidate(path);self.assertEqual(J,I)
            else:
                with self.assertRaises(ValueError): load_candidate(path)
            for key,value in (("optimal_max_sums",0),("ranges",[[0,625]]),("identity",{})):
                bad=deepcopy(plain(c));bad["plan"][key]=value
                path.write_text(json.dumps(bad))
                with self.assertRaises(ValueError): load_candidate(path)
            bad=deepcopy(plain(c));bad["indices"][0]=(A[0]+1)%51
            path.write_text(json.dumps(bad))
            with self.assertRaises(ValueError): load_candidate(path)


if __name__=="__main__":
    unittest.main()
