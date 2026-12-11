"""Independent literal Cartesian controls and full W32-44 minimum-block experiment."""
from itertools import combinations,product
from tempfile import TemporaryDirectory
from pathlib import Path
import json
import random
import unittest
from copy import deepcopy
from frontier_c3_exact_transversal_certificate import audit_minimum

from frontier_c3_exact_transversal_block import transversals,compile_native,compile_blocks,solve
from frontier_c3_guarded_recoloring import P
from frontier_c3_guarded_recoloring_hosted import rows
from frontier_c3_anchored_motif_census import compile_native as cc
from frontier_c3_forbidden_spectrum import compile_native as cs
from frontier_c3_w38_verifier import compile_native as cv
from frontier_c3_incremental import _vector
from gio_generalized_gq import model
from test_frontier_c3_guarded_recoloring import dense
from test_frontier_c3_minimal_cover import ROOT


def literal(S,I,d,B):
    for v in product(*(D for i,D in B)):
        A=list(I)
        for (i,D),p in zip(B,v):A[i]=p
        if dense(S,A,d) and all(dense(S,tuple(A)+(p,),d) for p in range(51)):
            return tuple(A)
    return None


class FrontierC3ExactTransversal(unittest.TestCase):
    def test_exact_transversal_and_refusal(self):
        # Triangle has packing 1 but transversal 2.
        H=((0,1),(1,2),(0,2))
        q=transversals(H)
        self.assertEqual(q["minimum"],2)
        self.assertEqual(q["blocks"],((0,1),(0,2),(1,2)))
        self.assertEqual(transversals(H,subset_cap=q["checked"]-1)["status"],"UNKNOWN")
        self.assertEqual(transversals(H,max_size=1)["status"],"NO_FEASIBLE")
        self.assertEqual(transversals(((),))["status"],"NO_FEASIBLE")
        self.assertEqual(transversals(())["blocks"],((),))

    def test_literal_small_blocks_and_caps(self):
        rng=random.Random(968)
        pool=[a+b for a in combinations(range(4),2) for b in combinations(range(4,8),2)]
        with TemporaryDirectory() as work:
            exe=compile_native(work);count=0
            for _ in range(18):
                S=tuple(rng.sample(pool,8));I=tuple(rng.randrange(51) for _ in range(7))
                if not dense(S,I,8):continue
                B=tuple((i,tuple(sorted(rng.sample([j for j in range(51) if j!=I[i]],2))))
                        for i in sorted(rng.sample(range(7),4)))
                expected=literal(S,I,8,B)
                q=compile_blocks(exe,8,4,S,I,(B,))
                self.assertEqual(q["status"],"COMPLETE")
                self.assertEqual(q["assignment"],expected)
                for key in ("subsets","work","search"):
                    if q[key]:
                        arg={"subsets":"subset_cap","work":"work_cap","search":"search_cap"}[key]
                        self.assertEqual(compile_blocks(exe,8,4,S,I,(B,),**{arg:q[key]-1})["status"],"UNKNOWN")
                count+=1
            self.assertGreaterEqual(count,8)
            # Old collision induced by fixed replacement; anchor isolated.
            S=((0,1,6,7),(0,1,8,9),(2,3,6,7),(2,3,8,9),(4,5,10,11))
            a=P.index((1,3,1,4));b=P.index((3,1,1,4));I=(a,b,a,a)
            B=((0,(b,)),(1,(a,)))
            q=compile_blocks(exe,12,6,S,I,(((0,(b,)),),B))
            self.assertEqual(q["assignment"],(b,a,a,a));self.assertFalse(q["rows"][0]["found"])
            self.assertEqual(len(q["rows"]),2)

    def test_disconnected_checksum_control(self):
        # Two closed 3-owner components have no balanced signed solution.
        S=((0,1,6,7),(1,2,7,8),(0,2,6,8),
           (3,4,9,10),(4,5,10,11),(3,5,9,11))
        I=(0,)*5
        with TemporaryDirectory() as work:
            exe=compile_native(work);v=cv(work);c=cc(work);s=cs(work)
            q=solve(exe,v,c,s,work,12,6,S,I)
            self.assertEqual(q['status'],'COMPLETE')
            self.assertEqual(q['minimum_changes'],0)
            self.assertEqual(q['compiler']['anchor_events'],0)
            self.assertEqual(audit_minimum(12,6,S,I,q)['status'],'VALID_MINIMUM')

    def test_w32_minimum_blocks(self):
        g=model("W32","correlated");d,S=rows(g,45)
        I=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())["palette_indices"][:44]
        for i,j in ((9,23),(41,5),(17,28),(18,33),(25,18),(28,38)):I[i]=j
        with TemporaryDirectory() as work:
            exe=compile_native(work);v=cv(work);c=cc(work);s=cs(work)
            q=solve(exe,v,c,s,work,d,g["aP"],S,I,timeout=300)
            self.assertEqual(q["status"],"COMPLETE")
            self.assertEqual(sum(q["initial_row"]),8)
            self.assertEqual(tuple(j for j,v in enumerate(q["initial_row"]) if v),(2,10,15,27,28,33,37,43))
            self.assertEqual(q["transversal"]["minimum"],4)
            self.assertEqual(len(q["transversal"]["blocks"]),31)
            H=[set(a+b)-{44} for a,b,p in q["witnesses"]]
            U=sorted(set.union(*H))
            for k in range(4):self.assertFalse(any(all(set(a)&e for e in H) for a in combinations(U,k)))
            self.assertEqual(q["transversal"]["blocks"],tuple(a for a in combinations(U,4) if all(set(a)&e for e in H)))
            self.assertEqual(q["minimum_changes"],4)
            self.assertEqual(tuple((i,v) for i,v in enumerate(q["assignment"]) if I[i]!=v),
                             ((1,14),(4,4),(15,8),(35,8)))
            pack=max(len(a) for k in range(len(H)+1) for a in combinations(H,k)
                     if sum(map(len,a))==len(set().union(*a)))
            self.assertEqual(pack,3)
            cert=audit_minimum(d,g["aP"],S,I,q)
            self.assertEqual(cert["status"],"VALID_MINIMUM")
            self.assertEqual(cert["blocks"],31)
            bad=deepcopy(q);bad["witnesses"]=bad["witnesses"][:-1]
            with self.assertRaises(ArithmeticError):audit_minimum(d,g["aP"],S,I,bad)
            bad=deepcopy(q);bad["assignment"]=I
            with self.assertRaises(ArithmeticError):audit_minimum(d,g["aP"],S,I,bad)
            # JSON roundtrip is the public receipt contract.
            self.assertEqual(audit_minimum(d,g["aP"],S,I,json.loads(json.dumps(q))),cert)
            q["independent_certificate"]=cert;q["maximum_packing"]=pack
            out=Path("frontier-output/exact-transversal");out.mkdir(parents=True,exist_ok=True)
            (out/"w32-44.json").write_text(json.dumps(q,sort_keys=True,separators=(",",":"))+"\n")
            h=q["compiler"]
            print("TRANSVERSAL",json.dumps(dict(status=q["status"],tau=q["transversal"]["minimum"],
                  blocks=len(q["transversal"]["blocks"]),minimum=q["minimum_changes"],
                  changes=[(i,a,b) for i,(a,b) in enumerate(zip(I,q["assignment"] or I)) if a!=b],
                  compiler={k:v for k,v in h.items() if k not in ("assignment","rows")},
                  rows=h["rows"],certificate=q["independent_certificate"],packing=pack)),flush=True)


if __name__=="__main__":unittest.main()
