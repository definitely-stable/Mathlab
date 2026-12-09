"""Literal census, native full-vs-delta and receipt mutation controls."""
from itertools import combinations
from math import comb
from copy import deepcopy
from tempfile import TemporaryDirectory
import json
import unittest

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector
from frontier_c3_w38_verifier import signature
from frontier_c3_w38_shard import native as full_native, aggregate as full_aggregate, \
    compile_native as compile_full
from frontier_c3_sharded_delta import geo, identity, counts, schedule, native, aggregate, compile_native
from frontier_c3_sharded_delta_hosted import hosted1280
from frontier_c3_transversal import DOUBLE_D6

GOOD=(1,0,0,0,0,1,0,0,0,0,0)
RECT=((0,1,4,5),(2,3,6,7),(0,1,6,7),(2,3,4,5))


def literal(S,I,m,d,h):
    X=[_vector(d,s,palette()[j]) for s,j in zip(S,I)]
    rows=[[0]*6 for _ in range(5**h)]
    coll=[]
    for k in (1,2,3):
        seen={}
        for ids in combinations(range(len(I)),k):
            x=tuple(sum(X[i][c] for i in ids)%5 for c in range(d))
            rows[signature(range(d),x,h)][k-1+(3 if max(ids)>=m else 0)]+=1
            if x in seen: coll.append((seen[x],ids))
            else: seen[x]=ids
    return tuple(tuple(r) for r in rows),coll


def full(exe,S,I,d,h,work):
    g=geo(S,d);R=((0,5**h),)
    receipts=[full_native(exe,g,I,work,*R[0],h=h,max_h=5)]
    return full_aggregate(g,I,receipts,ranges=R,h=h,max_h=5)


class FrontierC3ShardedDelta(unittest.TestCase):
    def test_literal_and_full_agreement(self):
        S=DOUBLE_D6;g=geo(S,20)
        with TemporaryDirectory() as work:
            exe=compile_native(work);old=compile_full(work)
            for h,k,m in ((0,1,10),(1,3,5),(5,3,10),(1,3,11)):
                rows,coll=literal(S,GOOD,m,20,h)
                self.assertFalse(coll)
                p=schedule(g,GOOD,m,h,k)
                self.assertEqual(p["rows"],rows)
                a=full(old,S[:m],GOOD[:m],20,1,work)
                z=[native(exe,g,GOOD,m,work,*span,h=h) for span in p["ranges"]]
                self.assertTrue(all(x["status"]=="DELTA_SHARD_VERIFIED" for x in z))
                q=aggregate(g,GOOD,m,z,anchor=a,h=h,k=k)
                self.assertEqual(q["checked"],full(old,S,GOOD,20,1,work)["checked"])
                self.assertEqual(q["coverage"]["fresh"],tuple(x-y for x,y in zip(counts(11),counts(m))))
                if m==11:
                    self.assertEqual(q["coverage"]["work"],0)
                    self.assertEqual(q["coverage"]["skipped"],counts(11))

    def test_cross_and_fresh_collision_and_old_only(self):
        with TemporaryDirectory() as work:
            exe=compile_native(work);old=compile_full(work)
            cases=((DOUBLE_D6,20,(0,)*11,10,"cross"),
                   ((RECT[0],RECT[2],RECT[1],RECT[3]),8,(0,)*4,2,"fresh"))
            for S,d,I,m,kind in cases:
                g=geo(S,d);p=schedule(g,I,m,h=1,k=2)
                a=full(old,S[:m],I[:m],d,1,work)
                self.assertTrue(literal(S,I,m,d,1)[1])
                z=[native(exe,g,I,m,work,*span,h=1) for span in p["ranges"]]
                bad=[x for x in z if x["status"]=="COLLISION"]
                self.assertTrue(bad)
                for x in bad:
                    w=x["witness"];both=max(w["left"])>=m and max(w["right"])>=m
                    self.assertEqual(both,kind=="fresh")
                with self.assertRaises(ArithmeticError): aggregate(g,I,m,z,anchor=a,h=1,k=2)
            # Old-only collision deliberately invisible to conditional delta.
            g=geo(RECT,8);I=(0,)*4
            z=native(exe,g,I,4,work,0,5,h=1)
            self.assertEqual(z["status"],"DELTA_SHARD_VERIFIED")
            self.assertEqual(z["coverage"]["work"],0)
            self.assertEqual(full_native(old,g,I,work,0,5,h=1)["status"],"COLLISION")
            bad=dict(status="COLLISION",checked=counts(4),identity=dict(n=4,dim=8))
            with self.assertRaises(ArithmeticError): aggregate(g,I,4,[z],anchor=bad,h=1,k=1)

    def test_fail_closed_mutations_and_caps(self):
        S=DOUBLE_D6;g=geo(S,20);m=10
        with TemporaryDirectory() as work:
            exe=compile_native(work);old=compile_full(work)
            a=full(old,S[:m],GOOD[:m],20,1,work)
            p=schedule(g,GOOD,m,h=1,k=3)
            z=json.loads(json.dumps([native(exe,g,GOOD,m,work,*span,h=1) for span in p["ranges"]]))
            self.assertEqual(aggregate(g,GOOD,m,z,anchor=a,h=1,k=3)["status"],"DELTA_VERIFIED")
            for bad in (z[:2],z+z[:1],[z[0]]*3):
                with self.assertRaises(ArithmeticError): aggregate(g,GOOD,m,bad,anchor=a,h=1,k=3)
            for key,val in (("status","VERIFIED"),("interval",[0,5]),("identity",{}),("rows",[]),
                            ("coverage",{"fresh":[0,0,0]}),("witness",{"order":3})):
                bad=deepcopy(z);bad[0][key]=val
                with self.assertRaises(ArithmeticError): aggregate(g,GOOD,m,bad,anchor=a,h=1,k=3)
            for key in ("source_sha256","assignment_sha256"):
                bad=deepcopy(a);bad["identity"][key]="0"*64
                with self.assertRaises(ArithmeticError): aggregate(g,GOOD,m,z,anchor=bad,h=1,k=3)
            for kw,reason in (({"pair_cap":0},"PAIR_CAP"),({"plan_cap":0},"PLAN_CAP"),
                              ({"bucket_cap":0},"BUCKET_CAP"),({"scan_cap":0},"SUM_CAP")):
                q=native(exe,g,GOOD,m,work,0,1,h=0,**kw)
                self.assertEqual((q["status"],q["reason"]),("UNKNOWN",reason))

    def test_frozen_and_new_exact_arithmetic(self):
        g,A,c=hosted1280()
        self.assertEqual((len(g["flags"]),len(A)),(5265,1280))
        self.assertEqual(counts(1280),(1280,818560,348706560))
        self.assertEqual(counts(1344),(1344,902496,403716544))
        self.assertEqual(tuple(comb(1344,k)-comb(1280,k) for k in (1,2,3)),
                         (64,83936,55009984))


if __name__=="__main__":
    unittest.main()
