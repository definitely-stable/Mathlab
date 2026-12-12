"""Conditioned closure, cycle witnesses, exact branch audit and genuine cases."""
from copy import deepcopy
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import unittest

from frontier_c3_product_cover_certificate import mask,graph,domain_mask
from frontier_c3_certified_product_cover import certify
from frontier_c3_conditioned_cover import conditioned,odd_cycles
from frontier_c3_conditioned_cover_certificate import audit,residual,local_rows
from frontier_c3_three_anchor_obstruction import compile_native,qualify
from frontier_c3_anchored_motif_census import compile_native as cc
from frontier_c3_forbidden_spectrum import compile_native as cs
from frontier_c3_w38_verifier import compile_native as cv
from frontier_c3_guarded_recoloring_hosted import rows
from frontier_c3_incremental import certificate as incremental
from frontier_c3_w38_progressive import frozen
from gio_generalized_gq import model
from test_frontier_c3_minimal_cover import ROOT
from test_frontier_c3_certified_product_cover import tensor,brute


class FrontierC3ConditionedCover(unittest.TestCase):
    def test_residual_and_cycles(self):
        E=tuple(map(mask,((0,51,102),(1,51),(0,52,103))))
        A=mask((0,1,51,52,102,103))
        X,R=residual(E,A,mask((0,51)),0)
        self.assertEqual(X,mask((1,102)))
        self.assertEqual(R,(mask((52,103)),))
        X,R=residual(E,A,mask((0,51,102)),0)
        self.assertIsNone(R)
        # 5-cycle and 7-cycle use valid distinct tripartite vertices.
        for c in ((0,51,1,52,102),(0,51,1,52,2,53,102)):
            R=tuple(sorted(mask((a,b)) for a,b in zip(c,c[1:]+c[:1])))
            cycles,_=odd_cycles(R)
            self.assertIn(set(c),[set(x) for x in cycles])
            self.assertIn((tuple(sorted(c)),(len(c)+1)//2),local_rows(R,cycles))
            with self.assertRaises(ArithmeticError):local_rows(R,(c[:-2]+(c[-1],c[-2]),))
        self.assertEqual(odd_cycles(R,path_cap=0),((),0))

    def test_exhaustive_and_branch_mutations(self):
        pool=tuple((p,51+q,102+z) for p,q,z in product(range(2),repeat=3))
        branch=None
        for m in range(256):
            E=tuple(e for j,e in enumerate(pool) if m&(1<<j));C=tensor(E)
            x=brute(E)
            M=next((((p,),(q,),(z,)) for p,q,z in product(range(2),repeat=3)
                     if (p,51+q,102+z) not in E),((),(),()))
            for cap in (1,9):
                z=conditioned(C,M,attempts=0,node_cap=cap,proposer="greedy")
                self.assertEqual(audit(C,json.loads(json.dumps(z)))["status"],"VALID")
                self.assertLessEqual(z["lower"],x);self.assertGreaterEqual(z["upper"],x)
                if z["status"]=="COMPLETE":self.assertEqual(z["lower"],x)
                if z["nodes"][0]["branch"] is not None:branch=(C,z)
        self.assertIsNotNone(branch)
        C,z=branch
        for change in ("child","keep","upper","cycle","swap","node_cap","path_work"):
            q=deepcopy(z)
            if change=="child":q["nodes"][0]["children"]=q["nodes"][0]["children"][:1]
            elif change=="keep":q["nodes"][1]["keep"]=()
            elif change=="upper":q["upper"]-=1
            elif change=="cycle":q["nodes"][0]["cycles"]=((0,1,51),)
            elif change=="swap":q["nodes"][0]["children"]=tuple(reversed(q["nodes"][0]["children"]))
            elif change=="node_cap":q["node_cap"]=1
            else:q["path_work"]=len(q["nodes"])*q["path_cap"]+1
            with self.assertRaises(ArithmeticError):audit(C,q)

    def test_genuine(self):
        g=model("W32","correlated");d,S=rows(g,45)
        I=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())["palette_indices"][:44]
        for i,j in ((9,23),(41,5),(17,28),(18,33),(25,18),(28,38),(1,14),(4,4),(15,8),(35,8)):I[i]=j
        cases=[("w32-42",d,g["aP"],S,tuple(I[:42]),3042,4732,498,15)]
        g=model("W33","correlated");d,S=rows(g,160)
        I=list(next(x for x in incremental()["fixtures"] if x["kind"]=="W33")["palette_indices"][:159])
        for i,p in ((24,3),(44,29),(45,3),(119,10),(8,7),(26,0),(32,17),(34,14),(46,9),(64,3),(109,10),(136,24)):I[i]=p
        cases.append(("w33-157",d,g["aP"],S,tuple(I[:157]),5060,5775,201,5))
        g,I=frozen();d,S=rows(g,428)
        cases.append(("w38-425",d,g["aP"],S,tuple(I[:425]),41230,41230,91,0))
        out=Path("frontier-output/conditioned-cover");out.mkdir(parents=True,exist_ok=True)
        with TemporaryDirectory() as work:
            e,c,s,v=compile_native(work),cc(work),cs(work),cv(work)
            for name,d,split,S,I,lo,hi,edges,triangles in cases:
                # Requalify parent exact counts and old family; do not
                # trust an artifact's unverified hypergraph.
                q=qualify(e,c,s,v,work,d,split,S,I)
                self.assertEqual(q["status"],"COMPLETE")
                inc={"w32-42":((5,17,19,23,26,29,38,39,42,43,46,47,48),
                       (1,4,6,7,8,9,14,21,27,28,37,40,46),
                       (0,2,4,5,11,12,15,23,25,29,30,32,35,36,38,39,45,47)),
                     "w33-157":((2,9,10,27,29,32,33,34,39,47,50),
                       (2,7,8,11,14,15,17,18,19,22,23,25,27,30,33,35,38,39,48,49),
                       (0,1,3,6,10,11,14,15,17,21,25,26,33,34,36,37,38,40,42,44,45,49,50))}
                # Full Research discovers all tests without numerical packages.
                # Always exercise real tensors and the integer checker there;
                # specialized CI additionally requires the full LP qualification.
                lp=os.environ.get("FRONTIER_CONDITIONED_COVER_LP")=="1"
                z=certify(q["counts"],inc.get(name,q["box"]["domains"]),
                          proposer="lp" if lp else "greedy",node_cap=41 if lp else 1,
                          attempts=1500 if lp else 0)
                prior=z
                z=conditioned(q["counts"],prior["domains"],prior=prior,
                              proposer="lp" if lp else "greedy",node_cap=81 if lp else 9,
                              attempts=300 if lp else 0)
                a=audit(q["counts"],json.loads(json.dumps(z)))
                self.assertEqual((prior["edges"],prior["triangles"]),(edges,triangles))
                self.assertGreaterEqual(z["lower"],prior["lower"]);self.assertLessEqual(z["upper"],prior["upper"])
                self.assertGreaterEqual(z["lower"],lo)
                self.assertLessEqual(z["upper"],q["analysis"]["compatible"])
                self.assertEqual(a["status"],"VALID")
                if lp:
                    self.assertLessEqual(z["upper"],hi)
                    if name=="w32-42":
                        self.assertLessEqual(z["upper"],3432)
                    elif name=="w33-157":
                        self.assertEqual((z["status"],z["lower"],z["upper"]),("COMPLETE",5060,5060))
                    else:self.assertEqual((z["status"],z["lower"],z["upper"]),("COMPLETE",41230,41230))
                (out/(name+".json")).write_text(json.dumps(dict(parent=q,certificate=z,audit=a),
                          sort_keys=True,separators=(",",":"))+"\n")
                print("CONDITIONED",name,json.dumps(a|{"status_box":z["status"],"domains":z["domains"],
                      "lp_queries":z["lp_queries"],"path_work":z["path_work"],
                      "parent_interval":[prior["lower"],prior["upper"]]}),flush=True)


if __name__=="__main__":unittest.main()
