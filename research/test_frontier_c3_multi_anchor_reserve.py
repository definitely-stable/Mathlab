"""Disjoint count differential, exact biclique closure, genuine two-anchor reserve."""
from itertools import combinations,product
from tempfile import TemporaryDirectory
from pathlib import Path
import json
import random
import unittest
from frontier_c3_multi_anchor_reserve import compile_native,projected,structural,rectangle,qualify,matrix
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
    out=Path("frontier-output/multi-anchor");out.mkdir(parents=True,exist_ok=True)
    (out/(name+".json")).write_text(json.dumps(q,sort_keys=True,separators=(",",":"))+"\n")
    print("RESERVE",name,json.dumps({k:q[k] for k in ("allowed","rectangle","structural","projected","sequential")}
          |{"mass":list(map(sum,q["counts"])),"row_degrees":[m.bit_count() for m in q["matrix"]]}),flush=True)


class FrontierC3MultiAnchor(unittest.TestCase):
    def test_rectangle_exhaustive(self):
        for bits in range(512):
            rows=tuple((bits>>(3*j))&7 for j in range(3))
            q=rectangle(rows,width=3)
            feasible=[]
            for l in range(1,8):
                for r in range(1,8):
                    if all(rows[i]&r==r for i in range(3) if l&(1<<i)):
                        L=tuple(i for i in range(3) if l&(1<<i));R=tuple(i for i in range(3) if r&(1<<i))
                        feasible.append((L,R))
            best=min(feasible,key=lambda x:(-len(x[0])*len(x[1]),-min(map(len,x)),x),default=((),()))
            self.assertEqual((q["left"],q["right"]),best)
            self.assertEqual(q["area"],len(best[0])*len(best[1]))
            f={tuple(map(len,x)) for x in feasible}
            self.assertEqual(q["frontier"],tuple(sorted((a,b) for a,b in f if not any(c>=a and d>=b and (c,d)!=(a,b) for c,d in f))))
            if q["area"]:
                self.assertEqual(rectangle(rows,width=3,cap=q["work"]),q)
                self.assertEqual(rectangle(rows,width=3,cap=q["work"]-1)["status"],"UNKNOWN")

    def test_small_literal_and_caps(self):
        rng=random.Random(921)
        pool=[a+b for a in combinations(range(4),2) for b in combinations(range(4,8),2)]
        with TemporaryDirectory() as work:
            e,c=compile_native(work),cc(work)
            for _ in range(4):
                S=tuple(rng.sample(pool,6));I=tuple(rng.randrange(51) for _ in range(4))
                self.assertTrue(dense(S,I,8))
                q=projected(e,8,4,S,I);z=structural(c,8,4,S,I)
                self.assertEqual(q["counts"],z["counts"])
                R=tuple(sum(1<<b for b in range(51) if dense(S,I+(a,b),8)) for a in range(51))
                self.assertEqual(matrix(q["counts"]),R)
                for k,v in (("sum_cap",q["fixed"]),("work_cap",q["work"]),("join_cap",q["joins"])):
                    if v:
                        self.assertEqual(projected(e,8,4,S,I,**{k:v-1})["status"],"UNKNOWN")
                        self.assertEqual(projected(e,8,4,S,I,**{k:v})["counts"],q["counts"])
                if z["events"]:
                    self.assertEqual(structural(c,8,4,S,I,event_cap=z["events"]-1)["status"],"UNKNOWN")

    def test_same_and_opposite_controls(self):
        # Same-side 2v2 rectangle and opposite-side orientation using
        # identical literal all-one values on four distinct supports.
        a,b,c,d=(0,1,4,5),(0,1,6,7),(2,3,4,5),(2,3,6,7)
        with TemporaryDirectory() as work:
            e=compile_native(work);z=cc(work)
            for S,kind in (((b,c,a,d),2),((c,d,a,b),3)):
                q=projected(e,8,4,S,(0,0));self.assertEqual(q["counts"],structural(z,8,4,S,(0,0))["counts"])
                self.assertGreater(q["counts"][2*kind][0],0)
                self.assertFalse(matrix(q["counts"])[0]&1)

    def test_genuine_reserves(self):
        g=model("W32","correlated");d,S=rows(g,45)
        I=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())["palette_indices"][:44]
        for i,j in ((9,23),(41,5),(17,28),(18,33),(25,18),(28,38),(1,14),(4,4),(15,8),(35,8)):I[i]=j
        cases=[("w32-43",d,g["aP"],S,tuple(I[:43]))]
        g=model("W33","correlated");d,S=rows(g,160)
        I=list(next(x for x in incremental()["fixtures"] if x["kind"]=="W33")["palette_indices"][:159])
        for i,p in ((24,3),(44,29),(45,3),(119,10),(8,7),(26,0),(32,17),(34,14),(46,9),(64,3),(109,10),(136,24)):I[i]=p
        cases.append(("w33-158",d,g["aP"],S,tuple(I[:158])))
        g,I=frozen();d,S=rows(g,427)
        cases.append(("w38-425",d,g["aP"],S,tuple(I[:425])))
        with TemporaryDirectory() as work:
            e,c,s,v=compile_native(work),cc(work),cs(work),cv(work)
            for name,d,split,S,I in cases:
                q=qualify(e,c,s,v,work,d,split,S,I)
                self.assertEqual(q["status"],"COMPLETE")
                self.assertGreater(q["rectangle"]["area"],0)
                if name!="w38-425":
                    self.assertIsNotNone(q["projected"])
                    # Independent local radix5 subset intersections, with
                    # literal overlap extension subtraction, not projection.
                    expected={"w32-43":([0,28,0,0,0,60,4,125],1336,494,(19,26)),
                              "w33-158":([0,23,0,0,0,42,0,15],1502,943,(23,41))}[name]
                    self.assertEqual(list(map(sum,q["counts"])),expected[0])
                    self.assertEqual(q["allowed"],expected[1]);self.assertEqual(q["rectangle"]["area"],expected[2])
                    self.assertEqual((len(q["rectangle"]["left"]),len(q["rectangle"]["right"])),expected[3])
                record(name,q)


if __name__=="__main__":unittest.main()
