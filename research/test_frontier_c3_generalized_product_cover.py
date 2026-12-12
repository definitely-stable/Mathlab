"""Rank-six generic proof, component and lattice caps, real four-anchor tensors."""
from copy import deepcopy
from itertools import combinations,product
from math import prod
from tempfile import TemporaryDirectory
from pathlib import Path
import json
import os
import random
import unittest
from frontier_c3_generalized_product_certificate import (
    audit,graph,lattice,component_exact,mask,validate,residual)
from frontier_c3_generalized_product_cover import certify
from frontier_c3_generalized_product_lattice_audit import audit_four
from frontier_c3_generalized_sparse_obstruction import qualify,essential,improve_box
from frontier_c3_anchored_motif_census import compile_native as cc
from frontier_c3_w38_verifier import compile_native as cv
from frontier_c3_guarded_recoloring_hosted import rows
from frontier_c3_incremental import certificate as incremental
from frontier_c3_w38_progressive import frozen
from gio_generalized_gq import model
from test_frontier_c3_minimal_cover import ROOT


def brute(D,E):
    opts=[tuple(tuple(d[i] for i in range(len(d)) if m>>i&1)
                for m in range(1,1<<len(d))) for d in D]
    best=0;B=tuple(() for d in D)
    for ds in product(*opts):
        v={51*j+p for j,d in enumerate(ds) for p in d}
        if not any(set(e)<=v for e in E) and prod(map(len,ds))>best:
            best=prod(map(len,ds));B=ds
    return best,B


class FrontierC3GeneralizedProduct(unittest.TestCase):
    def test_components_and_rank_six(self):
        rng=random.Random(933)
        for k in (3,4,5,6,8):
            D=((0,1),)*k
            pool=[tuple(51*j+rng.randrange(2) for j in a)
                  for h in range(2,min(k,6)+1) for a in combinations(range(k),h)]
            for i in range(4):
                E=tuple(sorted(set(rng.sample(pool,min(8,len(pool)))),key=lambda e:(len(e),e)))
                best,B=brute(D,E)
                z=certify(D,E,B,proposer="greedy")
                self.assertEqual(z["lower"],best);self.assertEqual(z["upper"],best)
                self.assertEqual(audit(D,E,json.loads(json.dumps(z)))["status"],"VALID")
                x=certify(D,E,B,node_cap=9,lattice_cap=32,component_cap=0,proposer="greedy")
                self.assertLessEqual(x["lower"],best);self.assertGreaterEqual(x["upper"],best)
                if x["status"]=="COMPLETE":self.assertEqual(x["lower"],best)
        D=((0,1),)*6;E=(tuple(51*j for j in range(6)),)
        self.assertEqual(component_exact(D,E)["volume"],32)
        A,em=validate(D,E);K=mask(51*j for j in range(5))
        X,R=residual(em,A,K,0);self.assertEqual((X,R),(1<<255,()))
        self.assertIsNone(residual(em,A,K|1<<255,0)[1])

    def test_lattice_and_mutations(self):
        rng=random.Random(934)
        for k in (1,2,3,4,6,8):
            N=(3,)*k;K=(0,)*k
            for _ in range(10):
                C={tuple(rng.randrange(3) for j in range(k)):rng.randrange(1,4*k) for _ in range(5)}
                C.pop((0,)*k,None)
                exact=max((prod(x) for x in product(range(1,4),repeat=k)
                           if all(sum(a*b for a,b in zip(w,x))<=b for w,b in C.items())),default=0)
                for cap in (0,3,4096):
                    b,w=lattice(N,K,C,cap)
                    self.assertGreaterEqual(b,exact)
                    if cap==4096:self.assertEqual(b,exact)
        D=((0,1),)*3;E=((0,51,102),(0,52,103),(1,51,103),(1,52,102))
        z=certify(D,E,((0,),(0,),(1,)),component_cap=0,proposer="greedy",node_cap=9)
        self.assertIsNotNone(z["nodes"][0]["branch"])
        for change in ("child","keep","upper","cut","floor","work"):
            b=deepcopy(z)
            if change=="child":b["nodes"][0]["children"]=b["nodes"][0]["children"][:1]
            elif change=="keep":b["nodes"][1]["keep"]=()
            elif change=="upper":b["upper"]+=1
            elif change=="cut":b["nodes"][0]["cuts"][0]["rhs"]-=1
            elif change=="floor":b["nodes"][0]["floor"]=b["lower"]+1
            else:b["nodes"][0]["lattice_work"]+=1
            with self.assertRaises(ArithmeticError):audit(D,E,b)

    def test_genuine(self):
        g=model("W32","correlated");d,S=rows(g,45)
        I=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())["palette_indices"][:44]
        for i,j in ((9,23),(41,5),(17,28),(18,33),(25,18),(28,38),(1,14),(4,4),(15,8),(35,8)):I[i]=j
        cases=[("w32-41",d,g["aP"],S,tuple(I[:41]))]
        g=model("W33","correlated");d,S=rows(g,160)
        I=list(next(x for x in incremental()["fixtures"] if x["kind"]=="W33")["palette_indices"][:159])
        for i,p in ((24,3),(44,29),(45,3),(119,10),(8,7),(26,0),(32,17),(34,14),(46,9),(64,3),(109,10),(136,24)):I[i]=p
        cases.append(("w33-156",d,g["aP"],S,tuple(I[:156])))
        g,I=frozen();d,S=rows(g,429)
        cases.append(("w38-425",d,g["aP"],S,tuple(I[:425])))
        seeds={
          "w32-41":((5,9,29),(5,17,19,20,23,26,29,33,38,39,42,46,47,48),
                     (4,6,7,9,14,17,21,27,28,37,40,46),(0,2,5,11,12,15,23,25,30,35,38,45,47,48)),
          "w33-156":((0,4,15,17,24,27,40,44,45),(29,39),
                     (2,5,7,11,14,15,17,18,19,21,23,25,27,28,30,33,35,38,39,40,45,49,50),
                     (0,4,5,6,8,10,11,13,14,15,17,18,22,25,28,31,32,33,34,35,36,37,38,39,40,42,43,44,46,47,49,50)),
          "w38-425":((0,1,2,3,4,6,7,9,10,12,13,14,16,17,19,20,22,24,25,26,27,29,30,32,34,35,36,37,38,39,40,42,44,46,47,48,49,50),
                     (0,1,3,5,6,8,11,12,13,14,16,17,20,25,26,29,32,34,35,36,37,44,46,48),
                     (0,2,4,7,9,10,12,15,18,19,22,23,24,27,28,29,30,31,32,33,34,36,38,39,40,41,42,43,44,45,46,47,48,49,50),
                     (0,1,3,6,9,12,16,19,22,24,26,29,32,34,35,36,37,41,43,44,45,46,48))}
        thresholds={"w32-41":(7056,57330),"w33-156":(13248,80960),"w38-425":(734160,864900)}
        locked={"w32-41":(8448,40960),"w33-156":(23408,64000),"w38-425":(734400,793600)}
        out=Path("frontier-output/generalized-product");out.mkdir(parents=True,exist_ok=True)
        lp=os.environ.get("FRONTIER_GENERALIZED_PRODUCT_LP")=="1"
        with TemporaryDirectory() as work:
            c,v=cc(work),cv(work)
            for name,d,split,S,I in cases:
                q=qualify(c,v,work,d,split,S,I);self.assertEqual(q["status"],"COMPLETE")
                D,E=graph(q["counts"],4);raw,_=essential(q["counts"],4)
                self.assertEqual(E,tuple(e for e in raw if len(e)>1))
                self.assertEqual(tuple(map(len,D)),tuple(51-sum(len(e)==1 and e[0]//51==j for e in raw) for j in range(4)))
                z=certify(D,E,seeds[name],proposer="lp" if lp else "greedy",
                          node_cap=81 if lp else 3,lattice_cap=2048 if lp else 64)
                a=audit(D,E,json.loads(json.dumps(z)));lo,hi=thresholds[name]
                self.assertGreaterEqual(z["lower"],lo);self.assertLessEqual(z["upper"],q["analysis"]["counts"][-1])
                independent=None
                if lp:
                    self.assertLessEqual(z["upper"],hi)
                    self.assertGreaterEqual(z["lower"],locked[name][0]);self.assertLessEqual(z["upper"],locked[name][1])
                    independent=audit_four(D,E,json.loads(json.dumps(z)))
                    self.assertEqual(independent["status"],"VALID")
                    self.assertLessEqual(independent["upper"],z["upper"])
                    for key in ("lower","nodes","leaves","cuts","coefficients","cycles","forced"):
                        self.assertEqual(independent[key],a[key])
                    print("FULL_LATTICE",name,json.dumps(independent),flush=True)
                (out/(name+".json")).write_text(json.dumps(dict(parent=q,certificate=z,audit=a,independent=independent),
                      sort_keys=True,separators=(",",":"))+"\n")
                print("GENERALIZED",name,json.dumps(a|{"proof_status":z["status"],"sizes":list(map(len,z["domains"])),
                      "lp_queries":z.get("lp_queries",0),"initial":lo,"domains":z["domains"]}),flush=True)


if __name__=="__main__":unittest.main()
