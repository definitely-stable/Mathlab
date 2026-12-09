"""Independent exact controls for the adaptive routing and unchanged full keys."""
from itertools import combinations
from math import comb
from tempfile import TemporaryDirectory
from pathlib import Path
import json
import subprocess
import unittest
from unittest.mock import patch

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector, assignment_text
from frontier_c3_compressed_index import geometry_text
from frontier_c3_w38_verifier import signature, native as monolithic, compile_native as compile_old
from frontier_c3_w38_shard import inputs, native, aggregate, compile_native, counts, digest
from frontier_c3_adaptive_signature import (profile, schedule, refinement, MAX_N,
                                          MAX_H, PAIR_CAP, PLAN_CAP, CENSUS_CAP)
from frontier_c3_adaptive_signature_hosted import hosted1152, prepare, load_candidate
from frontier_c3_transversal import DOUBLE_D6
from frontier_c3_weighted_shards_hosted import plain

GOOD=(1,0,0,0,0,1,0,0,0,0,0)
P=palette()


def geo(S,d):
    return f"{len(S)} {d}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)


def literal_rows(S,I,d,h):
    X=[_vector(d,s,P[j]) for s,j in zip(S,I)]
    rows=[[0,0,0] for _ in range(5**h)]
    for k in (1,2,3):
        for ids in combinations(range(len(I)),k):
            x=tuple(sum(X[i][c] for i in ids)%5 for c in range(d))
            rows[signature(range(d),x,h)][k-1]+=1
    return tuple(tuple(row) for row in rows)


class FrontierC3Adaptive(unittest.TestCase):
    def test_literal_census_refinement_and_native_full_keys(self):
        g=geo(DOUBLE_D6,20)
        a=profile(g,GOOD,4);b=profile(g,GOOD,5)
        for q in (a,b):
            self.assertEqual(q["rows"],literal_rows(DOUBLE_D6,GOOD,20,q["h"]))
        self.assertTrue(refinement(a["rows"],b["rows"]))
        self.assertLessEqual(b["max_bucket_keys"],a["max_bucket_keys"])
        self.assertEqual(schedule(g,GOOD)["selected"],4)
        self.assertIsNone(schedule(g,GOOD,sum_cap=0)["selected"])
        bad=list(b["rows"]);bad[0]=(bad[0][0]+1,)+bad[0][1:]
        with self.assertRaises(ArithmeticError): refinement(a["rows"],bad)
        with TemporaryDirectory() as work:
            exe=compile_native(work);old=compile_old(work)
            z=[native(exe,g,GOOD,work,*span,h=5,pair_cap=PAIR_CAP,plan_cap=PLAN_CAP,
                      max_n=MAX_N,max_h=MAX_H) for span in b["ranges"]]
            q=aggregate(g,GOOD,z,ranges=b["ranges"],h=5,pair_cap=PAIR_CAP,
                        plan_cap=PLAN_CAP,max_n=MAX_N,max_h=MAX_H,census_cap=b["census_cap"])
            self.assertEqual(q["checked"],(11,55,165))
            self.assertEqual(q["max_bucket_keys"],b["max_bucket_keys"])
            self.assertEqual(q["max_shard_sums"],b["optimal_max_sums"])
            self.assertEqual(monolithic(old,g,GOOD,work,h=4)["checked"],q["checked"])
            wrong=native(exe,g,GOOD,work,0,312,h=4,pair_cap=PAIR_CAP,
                         plan_cap=PLAN_CAP,max_n=MAX_N)
            with self.assertRaises(ArithmeticError):
                aggregate(g,GOOD,[wrong,z[1]],ranges=b["ranges"],h=5,pair_cap=PAIR_CAP,
                          plan_cap=PLAN_CAP,max_n=MAX_N,max_h=MAX_H,census_cap=b["census_cap"])
            coll=[native(exe,g,(0,)*11,work,*span,h=5,pair_cap=PAIR_CAP,plan_cap=PLAN_CAP,
                         max_n=MAX_N,max_h=MAX_H) for span in b["ranges"]]
            self.assertTrue(any(x["status"]=="COLLISION" for x in coll))
            with self.assertRaises(ArithmeticError):
                aggregate(g,(0,)*11,coll,ranges=b["ranges"],h=5,pair_cap=PAIR_CAP,
                          plan_cap=PLAN_CAP,max_n=MAX_N,max_h=MAX_H,census_cap=b["census_cap"])

    def test_real_anchor_and_forced_refinement(self):
        g,A,c=hosted1152()
        geo=geometry_text(g,range(len(A)))
        p=schedule(geo,A)
        self.assertEqual(p["selected"],4)
        a=p["profiles"][0]
        self.assertEqual((a["max_bucket_keys"],a["optimal_max_sums"]),(408251,127602538))
        self.assertEqual(plain(a["ranges"]),[[0,312],[312,625]])
        q=schedule(geo,A,bucket_cap=200000)
        self.assertEqual(q["selected"],5)
        self.assertEqual(q["profiles"][0]["blockers"],("BUCKET_CAP",))
        self.assertLessEqual(q["profiles"][1]["max_bucket_keys"],200000)
        self.assertTrue(refinement(q["profiles"][0]["rows"],q["profiles"][1]["rows"]))

    def test_exact_envelope_and_backward_defaults(self):
        g,A,_=hosted1152()
        I=A+(0,)*(MAX_N-len(A)); geo=geometry_text(g,range(MAX_N))
        self.assertEqual(counts(MAX_N),(1280,818560,348706560))
        self.assertEqual(sum(counts(MAX_N)),349526400)
        self.assertLessEqual(comb(1234,3),625*500000)
        self.assertGreater(comb(1235,3),625*500000)
        self.assertGreater(comb(MAX_N,3),625*500000)
        self.assertEqual((PLAN_CAP,CENSUS_CAP),(4000000,8000000))
        for kw in ({},{ "max_n":MAX_N },{"max_n":1281,"max_h":5},{"max_n":MAX_N,"max_h":6}):
            with self.assertRaises(ValueError): inputs(geo,I,5,**kw)
        self.assertEqual(inputs(geo,I,5,max_n=MAX_N,max_h=MAX_H)[0],1280)
        q=schedule(geo,I)
        self.assertEqual(q["profiles"][0]["status"],"PLAN_INFEASIBLE")
        self.assertGreater(q["profiles"][0]["bucket_lower_bound"],500000)
        self.assertEqual(q["selected"],5)
        self.assertEqual(q["profiles"][1]["checked"],counts(MAX_N))
        self.assertTrue(refinement(q["profiles"][0]["rows"],q["profiles"][1]["rows"]))
        c=dict(status="COMPLETE",qualification="UNVERIFIED_CANDIDATE",target=MAX_N,
               indices=I,anchor_assignment_sha256=digest(assignment_text(A)),
               old_checked=counts(len(A)),plan=q,search=[])
        with TemporaryDirectory() as work:
            path=Path(work)/"candidate.json"
            path.write_text(json.dumps(c))
            # The actual plan has been independently computed above; mock repeated
            # expensive census only in this parser mutation test.
            with patch("frontier_c3_adaptive_signature_hosted.schedule",return_value=q):
                _,_,J,_=load_candidate(path);self.assertEqual(J,I)
                c["plan"]=dict(q,selected=4);path.write_text(json.dumps(c))
                with self.assertRaises(ValueError): load_candidate(path)

    def test_staged_failure_and_preservation(self):
        g,A,c=hosted1152()
        old=dict(checked=counts(1152),shards=c["shards"],max_bucket_keys=c["max_bucket_keys"])
        plan=dict(ranges=((0,312),(312,625)),caps=dict(pairs=662976,plan=720000))
        with TemporaryDirectory() as work, \
             patch("frontier_c3_adaptive_signature_hosted.compile_native"), \
             patch("frontier_c3_adaptive_signature_hosted.native"), \
             patch("frontier_c3_adaptive_signature_hosted.old_schedule",return_value=plan), \
             patch("frontier_c3_adaptive_signature_hosted.aggregate",return_value=old), \
             patch("frontier_c3_adaptive_signature_hosted.compile_search"), \
             patch("frontier_c3_adaptive_signature_hosted.schedule",return_value={}), \
             patch("frontier_c3_adaptive_signature_hosted.extend") as ex:
            B=A+(0,)*64
            ex.side_effect=[dict(status="COMPLETE",indices=B),subprocess.TimeoutExpired("search",1)]
            q=prepare(work)
            self.assertEqual((q["status"],q["qualification"],q["indices"]),
                             ("TIMEOUT_SEARCH","UNVERIFIED_CANDIDATE",B))
            self.assertEqual([x["target"] for x in q["search"]],[1216,1280])
            ex.side_effect=[dict(status="COMPLETE",indices=((A[0]+1)%51,)+B[1:])]
            with self.assertRaises(ArithmeticError): prepare(work)


if __name__=="__main__":
    unittest.main()
