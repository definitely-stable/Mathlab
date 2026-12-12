"""Portable integer certificate mutation, exhaustive controls, genuine tensors."""
from copy import deepcopy
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import unittest

from frontier_c3_product_cover_certificate import audit,graph,domain_mask,SCALE
from frontier_c3_certified_product_cover import certify
from frontier_c3_three_anchor_obstruction import (classes,encode,compile_native,qualify)
from frontier_c3_anchored_motif_census import compile_native as cc
from frontier_c3_forbidden_spectrum import compile_native as cs
from frontier_c3_w38_verifier import compile_native as cv
from frontier_c3_guarded_recoloring_hosted import rows
from frontier_c3_incremental import certificate as incremental
from frontier_c3_w38_progressive import frozen
from gio_generalized_gq import model
from test_frontier_c3_minimal_cover import ROOT


def tensor(edges):
    # Synthetic count tensor: 2 values per group, all others unary forbidden.
    out={k:{} for k in classes()}
    for i in range(3):
        m=1<<i;out[m,m,2].update((p,1) for p in range(2,51))
    for e in edges:
        m=sum(1<<(v//51) for v in e);s=m&-m
        out[m,s,3][encode(tuple(v%51 for v in e))]=1
    return tuple((k,tuple(sorted(v.items()))) for k,v in sorted(out.items()))


def brute(E):
    return max((len(a)*len(b)*len(c) for a,b,c in product(((0,),(1,),(0,1)),repeat=3)
                if not any(set(e)<=set(a)|{51+v for v in b}|{102+v for v in c} for e in E)),default=0)


class FrontierC3ProductCover(unittest.TestCase):
    def test_exhaustive_small_and_cap(self):
        pool=tuple((p,51+q,102+z) for p,q,z in product(range(2),repeat=3))
        for m in range(256):
            E=tuple(e for j,e in enumerate(pool) if m&(1<<j));C=tensor(E)
            D,H,compatible=graph(C)
            self.assertEqual(H,tuple(sorted(E)))
            x=brute(E)
            M=next((((p,),(q,),(z,)) for p,q,z in product(range(2),repeat=3)
                     if (p,51+q,102+z) not in E),((),(),()))
            for cap in (1,9):
                z=certify(C,M,attempts=0,node_cap=cap,proposer="greedy")
                self.assertEqual(audit(C,json.loads(json.dumps(z)))["status"],"VALID")
                self.assertLessEqual(z["lower"],x);self.assertGreaterEqual(z["upper"],x)
                if z["status"]=="COMPLETE":self.assertEqual(z["lower"],x)
        with self.assertRaises(ValueError):certify(C,M,node_cap=0)

    def test_triangle_and_mutations(self):
        E=((0,51),(0,102),(51,102));C=tensor(E)
        z=certify(C,((1,),(0,1),(1,)),attempts=0,node_cap=1,proposer="greedy")
        self.assertEqual(z["triangles"],1);self.assertEqual(z["root_upper"],2)
        self.assertEqual(brute(E),2);self.assertEqual(z["status"],"COMPLETE")
        for field,value in (("upper",3),("lower",5),("graph_sha256","x")):
            b=deepcopy(z);b[field]=value
            with self.assertRaises(ArithmeticError):audit(C,b)
        b=deepcopy(z);b["nodes"][0]["cuts"][0]["rhs"]-=1
        with self.assertRaises(ArithmeticError):audit(C,b)
        b=deepcopy(z);c=next(c for c in b["nodes"][0]["cuts"] if c["packing"])
        c["packing"]=((c["packing"][0][0],5*SCALE),)
        with self.assertRaises(ArithmeticError):audit(C,b)
        # A true branch certificate with unresolved leaves; deleting a
        # child must fail even when remaining node IDs are valid.
        C=tensor(((0,51,102),(0,52,103),(1,51,103),(1,52,102)))
        M=((0,),(0,),(1,))
        z=certify(C,M,attempts=0,node_cap=9,proposer="greedy")
        self.assertIsNotNone(z["nodes"][0]["branch"])
        b=deepcopy(z);b["nodes"][0]["children"]=b["nodes"][0]["children"][:-1]
        with self.assertRaises(ArithmeticError):audit(C,b)
        b=deepcopy(z);b["nodes"][1]["removed"]=()
        with self.assertRaises(ArithmeticError):audit(C,b)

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
        out=Path("frontier-output/product-cover");out.mkdir(parents=True,exist_ok=True)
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
                lp=os.environ.get("FRONTIER_PRODUCT_COVER_LP")=="1"
                z=certify(q["counts"],inc.get(name,q["box"]["domains"]),
                          proposer="lp" if lp else "greedy",node_cap=41 if lp else 1,
                          attempts=1500 if lp else 0)
                a=audit(q["counts"],json.loads(json.dumps(z)))
                self.assertEqual((z["edges"],z["triangles"]),(edges,triangles))
                self.assertGreaterEqual(z["lower"],lo)
                self.assertLessEqual(z["upper"],q["analysis"]["compatible"])
                self.assertEqual(a["status"],"VALID")
                if lp:
                    self.assertLessEqual(z["upper"],hi);self.assertLessEqual(z["root_upper"],hi)
                    if name=="w38-425":self.assertEqual(z["status"],"COMPLETE")
                (out/(name+".json")).write_text(json.dumps(dict(parent=q,certificate=z,audit=a),
                          sort_keys=True,separators=(",",":"))+"\n")
                print("COVER",name,json.dumps(a|{"status_box":z["status"],"domains":z["domains"],
                      "triangles":z["triangles"],"lp_queries":z["lp_queries"],
                      "parent_interval":[q["box"]["lower"],q["box"]["upper"]]}),flush=True)


if __name__=="__main__":unittest.main()
