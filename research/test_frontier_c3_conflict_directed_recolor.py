"""Literal differential tests and genuine minimum-change receipts."""
from itertools import product,combinations
from tempfile import TemporaryDirectory
from pathlib import Path
import json
import random
import unittest

from frontier_c3_conflict_directed_recolor import search,directed,anchored_row
from frontier_c3_guarded_recoloring import P,score,digest
from frontier_c3_guarded_recoloring_hosted import frozen_proposal,rows
from frontier_c3_incremental import assignment_text
from frontier_c3_anchored_motif_census import compile_native as cc,census
from frontier_c3_forbidden_spectrum import compile_native as cs
from frontier_c3_w38_verifier import compile_native as cv
from frontier_c3_conditional_flow import literal_final
from frontier_c3_exceptional_mass import signs
from gio_generalized_gq import model
from test_frontier_c3_guarded_recoloring import dense
from test_frontier_c3_guarded_block_recolor import ROOT

RECT=((0,1,6,7),(0,1,8,9),(2,3,6,7),(2,3,8,9))


def record(name,q):
    p=Path("frontier-output/directed");p.mkdir(parents=True,exist_ok=True)
    (p/(name+".json")).write_text(json.dumps(q,sort_keys=True,separators=(",",":"))+"\n")
    print("DIRECTED",name,json.dumps({k:q.get(k) for k in ("status","reason","min_changes","changes","rounds","ledger","final_score")}),flush=True)


def brute(I,D,F,valid):
    R=sorted(D);best=None
    for v in product(*(D[i] for i in R)):
        A=list(I)
        for i,j in zip(R,v):A[i]=j
        if any(A[i]!=j for i,j in F.items()) or not valid(tuple(A)):continue
        k=sum(a!=b for a,b in zip(A,I))
        best=k if best is None else min(best,k)
    return best


class FrontierC3ConflictDirected(unittest.TestCase):
    def test_generic_exhaustive_domains_and_caps(self):
        rng=random.Random(926)
        for t in range(120):
            I=(0,)*5;D={i:(0,1,2) for i in range(5)}
            F={0:1} if t%2 else {}
            # Literal forbidden partial assignments (including multi-owner edges).
            bad=[tuple((i,rng.randrange(3)) for i in sorted(rng.sample(range(5),rng.randrange(1,4))))
                 for _ in range(12)]
            def oracle(A):
                for w in bad:
                    if all(A[i]==j for i,j in w):
                        return dict(status="REJECT",owners=tuple(i for i,j in w))
                return dict(status="ACCEPT")
            m=brute(I,D,F,lambda A:oracle(A)["status"]=="ACCEPT")
            q=search(I,D,F,oracle,radius_cap=4)
            self.assertEqual(q["status"],"COMPLETE" if m is not None and m<=4 else "NO_FEASIBLE")
            self.assertEqual(q["min_changes"],m if m is not None and m<=4 else None)
            if q["status"]=="COMPLETE":
                self.assertEqual(oracle(q["assignment"])["status"],"ACCEPT")
                self.assertTrue(all(x["status"]=="EXHAUSTED" for x in q["rounds"][:-1]))
        q=search((0,),{0:(0,1)},{},lambda A:dict(status="REJECT",owners=(0,)),node_cap=0)
        self.assertEqual((q["status"],q["assignment"],q["min_changes"]),("UNKNOWN",None,None))
        q=search((0,),{0:(0,1)},{0:1},lambda A:dict(status="ACCEPT"),radius_cap=0)
        self.assertEqual((q["status"],q["reason"]),("NO_FEASIBLE","FORCED_DISTANCE"))
        q=search((0,),{0:(0,1)},{},lambda A:dict(status="UNKNOWN",reason="CAP"))
        self.assertEqual((q["status"],q["reason"]),("UNKNOWN","CAP"))

    def test_threshold_witnesses(self):
        # A real rectangle with all-ones coefficients, final support free.
        S=RECT;I=(0,0,0);E=tuple((tuple(range(4)),s,0) for s in signs(4))
        for m,f in ((0,51),(200000,0),(200000,51)):
            row,w=anchored_row(S,E,I,m,f)
            self.assertEqual(row,literal_final(S,E,I,3))
            if w is None:
                self.assertLessEqual(sum(row),m);self.assertLessEqual(sum(v>0 for v in row),f)
            else:
                self.assertEqual(w["kind"],"MASS" if m==0 else "FORBIDDEN")
                self.assertEqual(w["owners"],(0,1,2))
                self.assertEqual(len(w["events"]),1)

    def test_four_owner_minimum_and_literal_global(self):
        # Two independent copies of #910's atomic swap, with disjoint
        # point/line coordinates. Each forced first move needs a second.
        S=RECT+tuple(tuple(c+4 if c<6 else c+8 for c in s) for s in RECT)
        # Remap to two disjoint typed blocks: original points 0..3,
        # second 4..7, original lines 8..11, second 12..15.
        S=tuple((s[0],s[1],s[2]+2,s[3]+2) for s in RECT)+tuple(
            (s[0]+4,s[1]+4,s[2]+6,s[3]+6) for s in RECT)+((16,17,18,19),)
        # Canonical split=10: compact points, then lines; anchor isolated.
        S=tuple((s[0],s[1],s[2]+2,s[3]+2) for s in S[:-1])+((8,9,18,19),)
        a=P.index((1,3,1,4));b=P.index((3,1,1,4))
        I=(a,b,a,a)*2;D={0:(a,b),1:(a,b),4:(a,b),5:(a,b)};F={0:b,4:b}
        self.assertTrue(dense(S,I,20))
        self.assertEqual(brute(I,D,F,lambda A:dense(S,A,20)),4)
        with TemporaryDirectory() as work:
            s,v,c=cs(work),cv(work),cc(work)
            q=directed(s,v,c,work,20,10,S,I,D,F)
            self.assertEqual((q["status"],q["min_changes"]),("COMPLETE",4))
            self.assertEqual(q["assignment"],(b,a,a,a)*2)
            self.assertEqual(q["allowed"],tuple(range(51)))
            self.assertEqual([x["status"] for x in q["rounds"]],["EXHAUSTED","EXHAUSTED","FOUND"])
            self.assertTrue(all(dense(S,q["assignment"]+(j,),20) for j in range(51)))
            for kw in (dict(radius_cap=3),dict(verify_cap=0),dict(planned_cap=0),dict(node_cap=0)):
                z=directed(s,v,c,work,20,10,S,I,D,F,**kw)
                self.assertEqual(z["status"],"NO_FEASIBLE" if "radius_cap" in kw else "UNKNOWN")
                self.assertIsNone(z["assignment"])
            record("double-atomic-swap",q)

    def test_genuine_w32_restricted_minimum(self):
        g=model("W32","correlated");d,S=rows(g,45)
        I=list(json.loads((ROOT/"frontier-2026-c3-magnitude-w32.json").read_text())["palette_indices"][:44])
        for i,j in ((9,23),(41,5),(17,28),(18,33)):I[i]=j
        I=tuple(I)
        self.assertEqual(digest(assignment_text(I)),"56e0db5efb834fe16fc53d7ed23be7aad90af41c343caba520e031db4edde948")
        D={25:(14,18),28:(22,38)}
        with TemporaryDirectory() as work:
            s,v,c=cs(work),cv(work),cc(work)
            q=directed(s,v,c,work,d,g["aP"],S,I,D,{},mass_limit=8,forbidden_limit=8,radius_cap=2)
            self.assertEqual((q["status"],q["min_changes"]),("COMPLETE",2))
            self.assertEqual(q["changes"],((25,18),(28,38)))
            self.assertEqual(q["final_score"],(8,8))
            self.assertTrue(dense(S,q["assignment"],d))
            record("w32-44-minimum",q)

    def test_genuine_w38_all_owner_domain(self):
        g,d,S,I,_,_=frozen_proposal()
        # Not a preselected repair pair: any owner may change. The known
        # forced collision must supply the branch owners.
        D={i:tuple(range(51)) for i in range(len(I))}
        with TemporaryDirectory() as work:
            s,v,c=cs(work),cv(work),cc(work)
            q=directed(s,v,c,work,d,g["aP"],S,I,D,{335:31},radius_cap=2)
            self.assertEqual((q["status"],q["min_changes"]),("COMPLETE",2))
            self.assertEqual(q["rounds"][0]["status"],"EXHAUSTED")
            self.assertEqual(q["trace"][0]["kind"],"OLD_COLLISION")
            self.assertIn(335,q["trace"][0]["owners"])
            self.assertEqual(q["assignment"][335],31)
            self.assertEqual(q["final_score"],(0,0))
            self.assertEqual(q["allowed"],tuple(range(51)))
            self.assertEqual(q["final"]["checked"],(768,294528,75202816))
            self.assertEqual(q["ledger"]["events"],3143)
            record("w38-768-minimum",q)


if __name__=="__main__":unittest.main()
