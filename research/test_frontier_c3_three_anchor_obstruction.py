"""Three-anchor exact tensor, genuine ternary obstructions, bounded box solver."""
from itertools import combinations,product
from tempfile import TemporaryDirectory
from pathlib import Path
import json
import random
import unittest
from frontier_c3_three_anchor_obstruction import (compile_native,projected,structural,analyze,box,
    qualify,classes,encode,decode,tables)
from frontier_c3_anchored_motif_census import compile_native as cc
from frontier_c3_forbidden_spectrum import compile_native as cs
from frontier_c3_w38_verifier import compile_native as cv
from frontier_c3_guarded_recoloring import P
from frontier_c3_guarded_recoloring_hosted import rows
from frontier_c3_incremental import certificate as incremental
from frontier_c3_w38_progressive import frozen
from gio_generalized_gq import model
from test_frontier_c3_guarded_recoloring import dense
from test_frontier_c3_minimal_cover import ROOT


def record(name,q):
    out=Path("frontier-output/three-anchor");out.mkdir(parents=True,exist_ok=True)
    (out/(name+".json")).write_text(json.dumps(q,sort_keys=True,separators=(",",":"))+"\n")
    print("THREE",name,json.dumps(dict(analysis={k:v for k,v in q["analysis"].items() if k!="essential"},
          essential=len(q["analysis"]["essential"]),box=q["box"],witness=q["witness"],
          structural=q["structural"],projected=q["projected"],samples=len(q["sequential"]["samples"]),
          sequential_work=q["sequential"]["work"],mass=[(k,sum(c for i,c in v)) for k,v in q["counts"]])),flush=True)


def toy(edges):
    D=((0,1),(0,1),(0,1));pairs={}
    for i,j in ((0,1),(0,2),(1,2)):
        pairs[i,j]=tuple(sum(1<<q for q in range(2) if (51*i+p,51*j+q) not in edges) if p<2 else 0 for p in range(51))
    essential=tuple(encode((p,q,z)) for p,q,z in product(range(2),repeat=3)
                    if (p,51+q,102+z) in edges and all(e not in edges for e in ((p,51+q),(p,102+z),(51+q,102+z))))
    valid=[v for v in product(range(2),repeat=3) if not any(set(e)<={v[0],51+v[1],102+v[2]} for e in edges)]
    return dict(domains=D,pairs=pairs,edges=edges,essential=essential,compatible=len(valid))


class FrontierC3ThreeAnchor(unittest.TestCase):
    def test_box_exhaustive(self):
        all3=tuple((p,51+q,102+z) for p,q,z in product(range(2),repeat=3))
        for mask in range(256):
            E=tuple(e for j,e in enumerate(all3) if mask&(1<<j))
            A=toy(E);z=box(A)
            expected=max((len(a)*len(b)*len(c) for a,b,c in product(((0,),(1,),(0,1)),repeat=3)
                          if not any(set(e)<=set(a)|{51+v for v in b}|{102+v for v in c} for e in E)),default=0)
            self.assertEqual(z["status"],"COMPLETE")
            self.assertEqual(z["lower"],expected);self.assertEqual(z["upper"],expected)
            b=box(A,cap=0)
            self.assertLessEqual(b["lower"],expected);self.assertGreaterEqual(b["upper"],expected)
        rng=random.Random(922)
        pool=tuple((51*i+p,51*j+q) for i,j in ((0,1),(0,2),(1,2)) for p,q in product(range(2),repeat=2))
        for _ in range(30):
            E=tuple(sorted(rng.sample(pool,4)+rng.sample(all3,3),key=lambda e:(len(e),e)))
            z=box(toy(E))
            expected=max((len(a)*len(b)*len(c) for a,b,c in product(((0,),(1,),(0,1)),repeat=3)
                          if not any(set(e)<=set(a)|{51+v for v in b}|{102+v for v in c} for e in E)),default=0)
            self.assertEqual(z["lower"],expected);self.assertEqual(z["upper"],expected)

    def test_literal_pairwise_falsifier(self):
        # Alternating six-cycle, both coordinate types. No proper
        # signed trade at all-ones; full alternating 3v3 is zero.
        C=tuple((min(i,(i+1)%6),max(i,(i+1)%6),6+min(i,(i+1)%6),6+max(i,(i+1)%6)) for i in range(6))
        S=tuple(C[i] for i in (1,3,5,0,2,4));I=(0,0,0)
        self.assertTrue(dense(S,I,12));self.assertFalse(dense(S,I+(0,0,0),12))
        for a,b in combinations(range(3,6),2):self.assertTrue(dense(S[:3]+(S[a],S[b]),I+(0,0),12))
        with TemporaryDirectory() as work:
            e,c=compile_native(work),cc(work)
            q=projected(e,12,6,S,I);z=structural(c,12,6,S,I)
            self.assertEqual(q["counts"],z["counts"])
            A=analyze(q["counts"]);self.assertIn(0,A["essential"])
            self.assertEqual(z["witnesses"][0][0],((3,4,5),(0,1,2)))
            self.assertEqual(projected(e,12,6,S,I,sum_cap=q["fixed"]-1)["status"],"UNKNOWN")
            self.assertEqual(projected(e,12,6,S,I,work_cap=q["work"]-1)["status"],"UNKNOWN")
            self.assertEqual(projected(e,12,6,S,I,join_cap=q["joins"]-1)["status"],"UNKNOWN")
            self.assertEqual(structural(c,12,6,S,I,event_cap=z["events"]-1)["status"],"UNKNOWN")
            T=tables(q["counts"])
            for p in product((0,1,2,17,50),repeat=3):
                bad=any(T[m,t][encode(tuple(p[j] for j in range(3) if m&(1<<j)))] for m in range(1,8) for t in (2,3))
                self.assertEqual(not bad,dense(S,I+p,12))

    def test_genuine(self):
        g=model("W32","correlated");d,S=rows(g,45)
        I=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())["palette_indices"][:44]
        for i,j in ((9,23),(41,5),(17,28),(18,33),(25,18),(28,38),(1,14),(4,4),(15,8),(35,8)):I[i]=j
        cases=[("w32-42",d,g["aP"],S,tuple(I[:42]))]
        g=model("W33","correlated");d,S=rows(g,160)
        I=list(next(x for x in incremental()["fixtures"] if x["kind"]=="W33")["palette_indices"][:159])
        for i,p in ((24,3),(44,29),(45,3),(119,10),(8,7),(26,0),(32,17),(34,14),(46,9),(64,3),(109,10),(136,24)):I[i]=p
        cases.append(("w33-157",d,g["aP"],S,tuple(I[:157])))
        g,I=frozen();d,S=rows(g,428)
        cases.append(("w38-425",d,g["aP"],S,tuple(I[:425])))
        with TemporaryDirectory() as work:
            e,c,s,v=compile_native(work),cc(work),cs(work),cv(work)
            for name,d,split,S,I in cases:
                q=qualify(e,c,s,v,work,d,split,S,I)
                self.assertEqual(q["status"],"COMPLETE",name)
                self.assertGreater(q["box"]["lower"],0)
                self.assertLessEqual(q["box"]["upper"],q["analysis"]["compatible"])
                self.assertEqual(q["analysis"]["pairwise"]-len(q["analysis"]["essential"]),q["analysis"]["compatible"])
                record(name,q)


if __name__=="__main__":unittest.main()
