"""Exact local versus global constraints, wide keys, W33-159 cover bound."""
from itertools import combinations,product
from tempfile import TemporaryDirectory
from pathlib import Path
import json
import random
import unittest

from frontier_c3_block_local_constraint_census import (compile_native,local_block,cover_minimum,baseline_witnesses,greedy_block,audit_cover_certificate)
from frontier_c3_exact_transversal_block import compile_native as cg,compile_blocks,transversals
from frontier_c3_guarded_recoloring import P
from frontier_c3_guarded_recoloring_hosted import rows
from frontier_c3_anchored_motif_census import compile_native as cc,census
from frontier_c3_forbidden_spectrum import compile_native as cs
from frontier_c3_w38_verifier import compile_native as cv
from frontier_c3_incremental import certificate as incremental
from gio_generalized_gq import model
from test_frontier_c3_guarded_recoloring import dense
from test_frontier_c3_exact_transversal_block import literal
from test_frontier_c3_minimal_cover import ROOT


def record(name,q,S):
    out=Path("frontier-output/block-local");out.mkdir(parents=True,exist_ok=True)
    (out/(name+".json")).write_text(json.dumps(dict(q,supports=S),sort_keys=True,separators=(",",":"))+"\n")
    print("LOCAL",name,json.dumps({k:v for k,v in q.items() if k not in ("assignment","initial_assignment","initial","final","initial_counts","final_counts","witnesses","block")}),flush=True)


class FrontierC3BlockLocal(unittest.TestCase):
    def test_cover_exact_and_cap(self):
        rng=random.Random(974)
        for _ in range(50):
            H=[tuple(sorted(rng.sample(range(8),rng.randrange(1,5)))) for _ in range(6)]
            a=transversals(H);b=cover_minimum(H,max_size=4)
            self.assertEqual(a["status"],b["status"])
            self.assertEqual(a["minimum"],b["minimum"])
            if b["cover"] is not None:self.assertIn(b["cover"],a["blocks"])
            self.assertEqual(cover_minimum(H,max_size=4,node_cap=b["nodes"]-1)["status"],"UNKNOWN")

    def test_literal_and_cross_word(self):
        rng=random.Random(975)
        pool=[a+b for a in combinations(range(4),2) for b in combinations(range(4,8),2)]
        with TemporaryDirectory() as work:
            e=compile_native(work);g=cg(work);s=cs(work);v=cv(work);c=cc(work)
            count=0
            for _ in range(12):
                S=tuple(rng.sample(pool,8));I=tuple(rng.randrange(51) for _ in range(7))
                if not dense(S,I,8):continue
                B=tuple((i,tuple(sorted(rng.sample([j for j in range(51) if j!=I[i]],2)))) for i in sorted(rng.sample(range(7),4)))
                a=compile_blocks(g,8,4,S,I,(B,))
                b=local_block(e,v,s,work,8,4,S,I,B)
                self.assertEqual(a["assignment"],b["assignment"]);self.assertEqual(b["assignment"],literal(S,I,8,B))
                if a["assignment"] is not None:self.assertEqual(a["rows"][0]["forbidden"],b["forbidden"])
                # Boundary at 15/16, 63/64, and 127.
                coords=(0,15,16,63,64,79,112,127)
                T=tuple(tuple(coords[i] for i in row) for row in S)
                # Full verifier envelope <=84; native core alone qualifies 128-bit layout,
                # using the independently certified isomorphic small input.
                from frontier_c3_block_local_constraint_census import _compile
                z=_compile(e,128,64,T,I,B,tuple(range(51)),200_000_000,5_000_000,400_000_000,100_000_000,180)
                self.assertEqual(z["assignment"],b["assignment"]);self.assertEqual(z["forbidden"],b["forbidden"])
                with self.assertRaises(ValueError):local_block(e,v,s,work,128,64,T,I,B)
                for key,cap in (("census_cap",b["nodes"]+b["scans"]),("event_cap",b["old_events"]+b["anchor_events"]),("work_cap",b["work"]),("search_cap",b["search"])):
                    if cap:self.assertEqual(local_block(e,v,s,work,8,4,S,I,B,**{key:cap-1})["status"],"UNKNOWN")
                count+=1
            self.assertGreaterEqual(count,8)

    def test_w32_global_comparison(self):
        g=model("W32","correlated");d,S=rows(g,45)
        I=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())["palette_indices"][:44]
        for i,j in ((9,23),(41,5),(17,28),(18,33),(25,18),(28,38)):I[i]=j
        R=(1,4,15,35);B=tuple((i,tuple(j for j in range(51) if j!=I[i])) for i in R)
        with TemporaryDirectory() as work:
            e=compile_native(work);gg=cg(work);s=cs(work);v=cv(work);c=cc(work)
            a=compile_blocks(gg,d,g["aP"],S,I,(B,));b=local_block(e,v,s,work,d,g["aP"],S,I,B)
            self.assertEqual(b["status"],"COMPLETE")
            self.assertEqual(a["assignment"],b["assignment"])
            self.assertEqual(a["rows"][0]["forbidden"],b["forbidden"])
            self.assertEqual(a["rows"][0]["targets"],b["targets"])
            self.assertEqual(a["rows"][0]["joins"],b["joins"])
            self.assertEqual(a["rows"][0]["matched"],b["matched"])
            self.assertEqual(a["search"],b["search"])
            self.assertEqual(b["anchor_events"],a["anchor_events"])
            # Independent per-anchor #906 union and exact canonical root counts.
            roots=[]
            for ri,i in enumerate(R):
                ids=tuple(j for j in range(len(I)) if j!=i and j not in R[:ri])+(i,)
                q=census(c,d,g["aP"],tuple(S[j] for j in ids),weighted=False)
                self.assertEqual(q["status"],"COMPLETE")
                roots.append((q["counts"][2],q["counts"][3]))
            self.assertEqual(b["root_counts"],tuple(roots))
            self.assertLess(b["old_events"],a["old_events"])
            b["global_events"]=a["old_events"]+a["anchor_events"];b["global_work"]=a["work"];b["global_subset_nodes"]=a["subsets"]
            record("w32-44",b,S)

    def test_w33_159_targeted(self):
        g=model("W33","correlated");d,S=rows(g,160)
        I=tuple(next(x for x in incremental()["fixtures"] if x["kind"]=="W33")["palette_indices"][:159])
        with TemporaryDirectory() as work:
            e=compile_native(work);s=cs(work);v=cv(work);c=cc(work)
            q=baseline_witnesses(c,s,d,g["aP"],S,I)
            self.assertEqual(sum(q["row"]),37);self.assertEqual(sum(x>0 for x in q["row"]),27)
            W=q["witnesses"];H=tuple(tuple(sorted(set(a+b)-{159})) for a,b,p in W)
            z=cover_minimum(H)
            self.assertEqual(z["status"],"COMPLETE");self.assertEqual(z["minimum"],12)
            self.assertEqual(cover_minimum(H,max_size=11)["status"],"NO_FEASIBLE")
            # Compact independent proof: ten disjoint singleton
            # families plus a three-edge triangle on a disjoint union.
            packing=((34,63,89,110,156),(8,11,19,23,154),(4,6,113,119,152),
                     (30,36,44,94,131),(33,109,114,115,147),(22,46,68,148,151),
                     (45,60,62,70,120),(21,32,35,51,73),(24,128,134,143,145),
                     (42,47,78,136,153))
            triangle=((25,26,65,67,138),(26,50,77,98,158),(28,64,75,138,158))
            groups=tuple((a,) for a in packing)+(triangle,)
            cert=audit_cover_certificate(d,g["aP"],S,I,W,groups,z["cover"])
            self.assertEqual(cert["minimum"],12)
            self.assertEqual(cert["group_bounds"],(1,)*10+(2,))
            with self.assertRaises(ArithmeticError):
                audit_cover_certificate(d,g["aP"],S,I,W,groups+(groups[0],),z["cover"])
            with self.assertRaises(ArithmeticError):
                audit_cover_certificate(d,g["aP"],S,I,W,groups,z["cover"][:-1])
            with self.assertRaises(ArithmeticError):
                audit_cover_certificate(d,g["aP"],S,I,W,groups[:-1]+((triangle[0],),),z["cover"])
            R,T=greedy_block(W,159)
            self.assertEqual(R,(24,44,45,119));self.assertEqual(T,(3,8,10,12,20,22,24,25,31,38,41))
            B=tuple((i,tuple(j for j in range(51) if j!=I[i])) for i in R)
            target=tuple(sorted(set(T)|{p for p,x in enumerate(q["row"]) if not x}))
            b=local_block(e,v,s,work,d,g["aP"],S,I,B,target=target,timeout=300)
            self.assertIn(b["status"],("COMPLETE","NO_FEASIBLE"))
            self.assertEqual(b["anchor_motifs"],(23,36242))
            self.assertEqual(b["anchor_events"],362489)
            self.assertEqual(b["status"],"COMPLETE")
            self.assertEqual(b["values"],(3,29,3,10))
            self.assertEqual(b["allowed"],target)
            self.assertEqual(sum(sum(x) for x in b["final_counts"]),18)
            # Independently enumerate the final literal witness set,
            # then measure the next structural lower bound, not a repair.
            f=baseline_witnesses(c,s,d,g["aP"],S,b["assignment"])
            self.assertEqual(f["row"],tuple(sum(x) for x in b["final_counts"]))
            J=tuple(tuple(sorted(set(a+t)-{159})) for a,t,p in f["witnesses"])
            after=cover_minimum(J)
            self.assertEqual(after["status"],"COMPLETE");self.assertEqual(after["minimum"],8)
            b.update(witnesses=W,cover=z,cover_groups=groups,cover_certificate=cert,
                     baseline_row=q["row"],greedy_target=T,retained_target=target,
                     final_witnesses=f["witnesses"],final_cover=after)
            record("w33-159",b,S)


if __name__=="__main__":unittest.main()
