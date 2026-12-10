"""Literal differential, atomic swap barrier, and genuine guarded blocks."""
from itertools import product,combinations
from tempfile import TemporaryDirectory
from pathlib import Path
import json
import random
import unittest

from frontier_c3_guarded_block_recolor import block,block_rows,active_pair,Limit
from frontier_c3_guarded_recoloring import P,score
from frontier_c3_guarded_recoloring_hosted import frozen_proposal,rows
from frontier_c3_conditional_flow import literal_final
from frontier_c3_anchored_motif_census import compile_native as cc,census
from frontier_c3_exceptional_mass import signs
from frontier_c3_forbidden_spectrum import compile_native as cs
from frontier_c3_w38_verifier import compile_native as cv
from frontier_c3_incremental import _vector
from gio_generalized_gq import model
from test_frontier_c3_guarded_recoloring import dense,ISOLATED
from test_frontier_c3_minimal_cover import ROOT


def events(c,d,split,S):
    q=census(c,d,split,S,weighted=False)
    if q["status"]!="COMPLETE":raise ArithmeticError("incomplete structural universe")
    return tuple((ids,s,0) for ids in q["motifs"] for s in signs(len(ids)))


def record(name,q):
    out=Path("frontier-output/guarded-block");out.mkdir(parents=True,exist_ok=True)
    (out/(name+".json")).write_text(json.dumps(q,sort_keys=True,separators=(",",":"))+"\n")
    print("BLOCK",name,json.dumps({k:q.get(k) for k in ("status","reason","owners","optimum","final_score","single_best","queries","guard_work","event_count","eval","allowed")}|{"feasible_count":len(q.get("feasible",())),"eligible_count":len(q.get("eligible",()))}),flush=True)


class FrontierC3GuardedBlock(unittest.TestCase):
    def test_atomic_swap_and_caps(self):
        S=ISOLATED;d=12;split=6
        a=P.index((1,3,1,4));b=P.index((3,1,1,4))
        I=(a,b,a,a);R=(0,1);D=((a,b),(a,b))
        self.assertTrue(dense(S,I,d))
        self.assertFalse(dense(S,(b,b,a,a),d))
        self.assertFalse(dense(S,(a,a,a,a),d))
        self.assertTrue(dense(S,(b,a,a,a),d))
        with TemporaryDirectory() as work:
            s,v,c=cs(work),cv(work),cc(work)
            q=block(s,v,c,work,d,split,S,I,R,D,min_changes=2)
            self.assertEqual(q["status"],"COMPLETE")
            self.assertEqual(q["optimum"],(b,a))
            self.assertEqual(set(q["feasible"]),{(a,b),(b,a)})
            self.assertEqual(q["allowed"],tuple(range(51)))
            self.assertEqual(block(s,v,c,work,d,split,S,I,R,((b,),(b,)))["status"],"NO_FEASIBLE")
            for kw in (dict(query_cap=q["queries"]-1),dict(eval_cap=0),dict(work_cap=0)):
                z=block(s,v,c,work,d,split,S,I,R,D,min_changes=2,**kw)
                self.assertEqual(z["status"],"UNKNOWN");self.assertIsNone(z["assignment"])
            z=block(s,v,c,work,d,split,S,I,R,D,min_changes=2,query_cap=q["queries"],eval_cap=q["eval"]["charged"])
            self.assertEqual(z["optimum"],q["optimum"])
            record("atomic-swap",q)

    def test_literal_factorization(self):
        rng=random.Random(951)
        pool=[a+b for a in combinations(range(5),2) for b in combinations(range(5,10),2)]
        with TemporaryDirectory() as work:
            c=cc(work);s=cs(work);v=cv(work)
            for _ in range(10):
                S=tuple(rng.sample(pool,8));I=tuple(rng.randrange(51) for _ in range(7))
                if not dense(S,I,10):continue
                R=tuple(rng.sample(range(7),2))
                D=tuple(tuple(dict.fromkeys((I[i],*rng.sample(range(51),4)))) for i in R)
                E=events(c,10,5,S);table,ledger=block_rows(S,I,E,R,D)
                valid=[]
                for x in product(*D):
                    A=list(I)
                    for i,j in zip(R,x):A[i]=j
                    self.assertEqual(table[x],literal_final(S,E,A,7))
                    if dense(S,A,10):valid.append(x)
                q=block(s,v,c,work,10,5,S,I,R,D,nonworse=False)
                self.assertEqual(set(q["feasible"]),set(valid))
                self.assertEqual(q["optimum"],min(valid,key=lambda x:(score(table[x]),sum(a!=I[i] for i,a in zip(R,x)),x)))
                if ledger["charged"]:
                    with self.assertRaises(Limit):block_rows(S,I,E,R,D,ledger["charged"]-1)

    def test_genuine_w32_full_pair(self):
        g=model("W32","correlated");d,S=rows(g,45);split=g["aP"]
        I=list(json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())["palette_indices"][:44])
        # Exact final accepted moves from #909 receipt.
        for i,j in ((9,23),(41,5),(17,28),(18,33)):I[i]=j
        with TemporaryDirectory() as work:
            s,v,c=cs(work),cv(work),cc(work)
            E=events(c,d,split,S);self.assertEqual(score(literal_final(S,E,I,44)),(14,13))
            R=active_pair(S,I,E);self.assertEqual(len(R),2)
            q=block(s,v,c,work,d,split,S,I,R,(tuple(range(51)),)*2)
            self.assertEqual(q["status"],"COMPLETE")
            self.assertLessEqual(q["final_score"],(14,13))
            self.assertEqual(len(q["candidate_scores"]),2601)
            self.assertTrue(dense(S,q["assignment"],d))
            record("w32-44",q)

    def test_genuine_w38_forced_pair(self):
        g,d,S,I,moves,c0=frozen_proposal()
        # The single move 335:22->31 fails on old pair (43,335)=(42,336).
        # Remove 42 as well; search all 51 values for 42 while forcing 335.
        with TemporaryDirectory() as work:
            s,v,c=cs(work),cv(work),cc(work)
            q=block(s,v,c,work,d,g["aP"],S,I,(335,42),((31,),tuple(range(51))),min_changes=2)
            self.assertIn(q["status"],("COMPLETE","NO_FEASIBLE"))
            if q["status"]=="COMPLETE":
                self.assertEqual(q["assignment"][335],31)
                self.assertNotEqual(q["assignment"][42],I[42])
                self.assertEqual(q["final_score"],(0,0))
            record("w38-768-forced",q)


if __name__=="__main__":unittest.main()
