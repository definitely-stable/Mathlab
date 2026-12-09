"""Independent dense, monolithic and adversarial receipt controls."""
from copy import deepcopy
from itertools import combinations
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import unittest
from unittest.mock import patch

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector, assignment_text
from frontier_c3_compressed_index import geometry_text
from frontier_c3_w38_verifier import native as monolithic, compile_native as compile_old
from frontier_c3_w38_shard import (native, aggregate, compile_native, counts,
                                    identity, digest, partition, MAX_N, RANGES)
from frontier_c3_w38_shard_hosted import hosted1062, load_candidate, prepare
from frontier_c3_transversal import DOUBLE_D6

P=palette()
RECT=((0,1,4,5),(2,3,6,7),(0,1,6,7),(2,3,4,5))
SYNTH=DOUBLE_D6
GOOD=(1,0,0,0,0,1,0,0,0,0,0)


def geo(S,d):
    return f"{len(S)} {d}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)


def dense(d,S,I):
    X=[_vector(d,s,P[j]) for s,j in zip(S,I)]
    for k in (1,2,3):
        seen=set()
        for ids in combinations(range(len(I)),k):
            x=tuple(sum(X[i][c] for i in ids)%5 for c in range(d))
            if x in seen:
                return False
            seen.add(x)
    return True


class FrontierC3Sharded(unittest.TestCase):
    def test_exact_native_and_monolithic_agreement(self):
        g=geo(SYNTH,20)
        self.assertTrue(dense(20,SYNTH,GOOD))
        with TemporaryDirectory() as work:
            exe=compile_native(work);old=compile_old(work)
            for h,R in ((0,((0,1),)),(1,((0,1),(1,3),(3,5))),(4,RANGES)):
                z=[native(exe,g,GOOD,work,*span,h=h) for span in R]
                for receipt in z:
                    self.assertEqual(receipt["status"],"SHARD_VERIFIED")
                result=aggregate(g,GOOD,reversed(z),ranges=R,h=h)
                q=monolithic(old,g,GOOD,work,h=h,bucket_cap=500000,
                             sum_cap=200000000,pair_cap=comb(MAX_N,2),plan_cap=625*MAX_N)
                self.assertEqual(q["status"],"VERIFIED")
                self.assertEqual(result["checked"],q["checked"])
                rows=tuple(row for receipt in z for row in receipt["rows"])
                self.assertEqual(rows,q["rows"])
                self.assertEqual(result["total_sums"],sum(counts(len(GOOD))))

    def test_collision_and_caps_fail_closed(self):
        with TemporaryDirectory() as work:
            exe=compile_native(work);old=compile_old(work)
            for S,d,I in ((RECT,8,(0,)*4),(SYNTH,20,(0,)*11)):
                g=geo(S,d)
                self.assertFalse(dense(d,S,I))
                z=[native(exe,g,I,work,*span) for span in RANGES]
                bad=[x for x in z if x["status"]=="COLLISION"]
                self.assertTrue(bad)
                self.assertTrue(all(x["witness"]["order"] in (2,3) for x in bad))
                self.assertEqual(monolithic(old,g,I,work,h=4)["status"],"COLLISION")
                with self.assertRaises(ArithmeticError): aggregate(g,I,z)
            g=geo(SYNTH,20)
            for kw,reason in (({"pair_cap":0},"PAIR_CAP"),({"plan_cap":0},"PLAN_CAP"),
                              ({"bucket_cap":0},"BUCKET_CAP"),({"sum_cap":0},"SUM_CAP")):
                z=native(exe,g,GOOD,work,0,1,h=0,**kw)
                self.assertEqual((z["status"],z["reason"],z["checked"]),("UNKNOWN",reason,(0,0,0)))
            with self.assertRaises(ValueError): native(exe,g,GOOD,work,0,626)
            with self.assertRaises(ValueError): native(exe,g,GOOD,work,1,1)

    def test_aggregate_receipt_mutations(self):
        g=geo(SYNTH,20)
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            z=[native(exe,g,GOOD,work,*span) for span in RANGES]
            # JSON transport is the same format as hosted artifacts.
            z=json.loads(json.dumps(z))
            self.assertEqual(aggregate(g,GOOD,z)["checked"],(11,55,165))
            for bad in (z[:1],z+z[:1],[z[0],z[0]],[]):
                with self.assertRaises(ArithmeticError): aggregate(g,GOOD,bad)
            for key,value in (("status","VERIFIED"),("reason","TIMEOUT"),("checked",[0,0,0]),
                              ("interval",[0,311]),("caps",{"sums":200000000}),
                              ("witness",{"order":2}),("identity",{"n":11})):
                bad=deepcopy(z);bad[0][key]=value
                with self.assertRaises(ArithmeticError): aggregate(g,GOOD,bad)
            # Even a row permutation preserving total count must fail independent census.
            bad=deepcopy(z)
            i,j=next((i,j) for i in range(len(bad[0]["rows"])) for j in range(i+1,len(bad[0]["rows"]))
                     if bad[0]["rows"][i]!=bad[0]["rows"][j])
            bad[0]["rows"][i],bad[0]["rows"][j]=bad[0]["rows"][j],bad[0]["rows"][i]
            with self.assertRaises(ArithmeticError): aggregate(g,GOOD,bad)
            for key in ("source_sha256","assignment_sha256","native_source_sha256"):
                bad=deepcopy(z);bad[1]["identity"][key]="0"*64
                with self.assertRaises(ArithmeticError): aggregate(g,GOOD,bad)
            for ranges in (((0,311),(312,625)),((0,313),(312,625)),((1,625),),
                           ((0,625),(0,625)),((0,624),)):
                with self.assertRaises(ValueError): partition(ranges,625)
            with self.assertRaises(ArithmeticError): aggregate(g,(0,)*11,z)

    def test_sum_cap_is_local_not_global(self):
        g=geo(SYNTH,20)
        with TemporaryDirectory() as work:
            exe=compile_native(work);old=compile_old(work)
            z=[native(exe,g,GOOD,work,*span) for span in RANGES]
            cap=max(sum(x["checked"]) for x in z)
            self.assertLess(cap,sum(counts(11)))
            z=[native(exe,g,GOOD,work,*span,sum_cap=cap) for span in RANGES]
            self.assertEqual(aggregate(g,GOOD,z,sum_cap=cap)["status"],"VERIFIED")
            self.assertEqual(monolithic(old,g,GOOD,work,h=4,sum_cap=cap)["reason"],"SUM_CAP")

    def test_frozen_1062_and_candidate_scope(self):
        g,A=hosted1062()
        self.assertEqual((len(g["flags"]),len(A),A[-6:]),(5265,1062,(24,30,33,48,1,31)))
        self.assertEqual(counts(1062),(1062,563391,199064820))
        self.assertEqual(counts(MAX_N),(1088,591328,214060736))
        self.assertGreater(sum(counts(MAX_N)),200000000)
        I=A+(0,)*(MAX_N-len(A))
        c=dict(status="COMPLETE",qualification="UNVERIFIED_CANDIDATE",target=MAX_N,
               indices=I,old_checked=counts(len(A)),anchor_assignment_sha256=digest(assignment_text(A)),
               identity=identity(geometry_text(g,range(len(I))),I,4),search=None)
        with TemporaryDirectory() as work:
            p=Path(work)/"candidate.json";p.write_text(json.dumps(c))
            _,_,J=load_candidate(p)
            self.assertEqual(J,I)  # shape and identity, never an equality certificate
            for k,v in (("qualification","VERIFIED"),("status","UNKNOWN"),("target",1062),
                        ("identity",{}),("indices",((A[0]+1)%51,)+I[1:])):
                p.write_text(json.dumps(dict(c,**{k:v})))
                with self.assertRaises(ValueError): load_candidate(p)
            with patch("frontier_c3_w38_shard_hosted.compile_full"), \
                 patch("frontier_c3_w38_shard_hosted.compile_search"), \
                 patch("frontier_c3_w38_shard_hosted.verify",return_value=counts(1062)), \
                 patch("frontier_c3_w38_shard_hosted.extend",side_effect=subprocess.TimeoutExpired("search",1)):
                q=prepare(work)
                self.assertEqual((q["status"],q["qualification"],q["indices"]),
                                 ("TIMEOUT_SEARCH","UNVERIFIED_CANDIDATE",A))


if __name__=="__main__":
    unittest.main()
