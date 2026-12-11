"""Exact sparse arity relations, component isolation, wide W33 minimum repair."""
from itertools import combinations,product
from tempfile import TemporaryDirectory
from pathlib import Path
from copy import deepcopy
import json
import random
import unittest

from frontier_c3_factorized_wide_block import compile_native,wide_block,_compile
from frontier_c3_block_local_constraint_census import (compile_native as cp,local_block,
    baseline_witnesses,audit_cover_certificate,cover_minimum)
from frontier_c3_guarded_recoloring import P
from frontier_c3_guarded_recoloring_hosted import rows
from frontier_c3_anchored_motif_census import compile_native as cc
from frontier_c3_forbidden_spectrum import compile_native as cs
from frontier_c3_w38_verifier import compile_native as cv
from frontier_c3_incremental import certificate as incremental
from gio_generalized_gq import model
from test_frontier_c3_guarded_recoloring import dense
from test_frontier_c3_exact_transversal_block import literal
from test_frontier_c3_minimal_cover import ROOT

R=(8,26,32,34,46,64,109,136)
PACK=((8,11,19,23,154),(22,46,68,148,151),(25,76,84,86,136),
      (26,50,77,98,158),(32,36,44,92,99),(33,109,114,115,147),
      (34,63,89,110,156),(51,64,70,73,138))
ORIGINAL_GROUPS=(((34,63,89,110,156),),((8,11,19,23,154),),
    ((4,6,113,119,152),),((30,36,44,94,131),),((33,109,114,115,147),),
    ((22,46,68,148,151),),((45,60,62,70,120),),((21,32,35,51,73),),
    ((24,128,134,143,145),),((42,47,78,136,153),),
    ((25,26,65,67,138),(26,50,77,98,158),(28,64,75,138,158)))
ORIGINAL_COVER=(8,21,24,26,34,44,45,46,64,109,119,136)


def record(name,q):
    out=Path("frontier-output/factorized-wide");out.mkdir(parents=True,exist_ok=True)
    (out/(name+".json")).write_text(json.dumps(q,sort_keys=True,separators=(",",":"))+"\n")
    print("WIDE",name,json.dumps({k:q.get(k) for k in ("status","old_motifs","anchor_motifs","nodes","scans",
          "old_events","anchor_events","work","search","targets","joins","matched","components",
          "private_probes","private_rejects","half_rows","relation_checks","forward_prunes","tuples","peak_half",
          "dfs_nodes","arity_counts","values","allowed","residual_certificate","original_certificate")}
          |{"initial_mass":sum(map(sum,q.get("initial_counts",()))),"final_mass":sum(map(sum,q.get("final_counts",()))) if q.get("assignment") else None}),flush=True)


def direct(S,I,d,B,T):
    for v in product(*(D for i,D in B)):
        A=list(I)
        for (i,D),p in zip(B,v):A[i]=p
        if dense(S,A,d) and all(dense(S,tuple(A)+(p,),d) for p in T):return tuple(A)
    return None


class FrontierC3FactorizedWide(unittest.TestCase):
    def test_components_and_caps(self):
        # Two coordinate-disjoint 2x2 rectangles + isolated anchor.
        S=tuple((p,p+1,l,l+1) for u in (0,4)
                for p in (u,u+2) for l in (10+u,12+u))+((8,9,18,19),)
        a=P.index((1,3,1,4));b=P.index((3,1,1,4));I=(a,b,a,a)*2
        c=P.index((2,2,1,4))
        # Shared third option creates a genuine binary nogood in each
        # rectangle. Singleton swap domains alone have no live nogoods.
        B=tuple((i,tuple(sorted(D))) for i,D in ((0,(b,c)),(1,(a,c)),(4,(b,c)),(5,(a,c))))
        with TemporaryDirectory() as work:
            e=compile_native(work);v=cv(work);s=cs(work)
            q=wide_block(e,v,s,work,20,10,S,I,B)
            self.assertEqual(q["assignment"],direct(S,I,20,B,range(51)))
            self.assertIsNotNone(q["assignment"])
            swap=((0,(b,)),(1,(a,)),(4,(b,)),(5,(a,)))
            self.assertEqual(wide_block(e,v,s,work,20,10,S,I,swap)["assignment"],(b,a,a,a)*2)
            self.assertEqual(q["components"],(3,12))
            for key,cap in (("census_cap",q["nodes"]+q["scans"]),
                            ("event_cap",q["old_events"]+q["anchor_events"]),
                            ("work_cap",q["work"]),("search_cap",q["search"]),
                            ("target_cap",q["targets"]),("tuple_cap",q["tuples"])):
                if cap:
                    self.assertEqual(wide_block(e,v,s,work,20,10,S,I,B,**{key:cap-1})["status"],"UNKNOWN")
                    self.assertEqual(wide_block(e,v,s,work,20,10,S,I,B,**{key:cap})["assignment"],q["assignment"])
            # Locked one-owner changes are truly infeasible.
            z=wide_block(e,v,s,work,20,10,S,I,(swap[0],swap[2]))
            self.assertEqual(z["status"],"NO_FEASIBLE")
            self.assertIsNone(z["assignment"])

    def test_six_active_literal_control(self):
        # Alternating signed cycle: every coordinate occurs twice, on
        # opposite signs; six all-ones columns yield a literal 3v3.
        S=tuple((min(i,(i+1)%6),max(i,(i+1)%6),
                 8+min(i,(i+1)%6),8+max(i,(i+1)%6)) for i in range(6))
        S+=((6,7,14,15),)
        rng=random.Random(985)
        I=next(A for A in (tuple(rng.randrange(1,51) for _ in range(6)) for _ in range(100))
               if dense(S,A,16))
        one=P.index((1,1,1,1))
        self.assertNotIn(one,I)
        B=tuple((i,tuple(sorted((one,next(p for p in range(1,51) if p!=v))))) for i,v in enumerate(I))
        self.assertFalse(dense(S,(one,)*6,16))
        with TemporaryDirectory() as work:
            e=compile_native(work);v=cv(work);s=cs(work)
            q=wide_block(e,v,s,work,16,8,S,I,B,target=())
            self.assertEqual(q["assignment"],direct(S,I,16,B,()))
            self.assertGreaterEqual(q["arity_counts"][6],1)
            self.assertEqual(q["components"],(63,))

    def test_wide_literal_and_cross_word(self):
        rng=random.Random(984)
        pool=[a+b for a in combinations(range(4),2) for b in combinations(range(4,8),2)]
        with TemporaryDirectory() as work:
            e=compile_native(work);v=cv(work);s=cs(work)
            count=0
            for _ in range(15):
                S=tuple(rng.sample(pool,10));I=tuple(rng.randrange(51) for _ in range(9))
                if not dense(S,I,8):continue
                B=tuple((i,tuple(sorted(rng.sample([j for j in range(51) if j!=I[i]],2))))
                        for i in sorted(rng.sample(range(9),8)))
                T=tuple(sorted(rng.sample(range(51),3)))
                q=wide_block(e,v,s,work,8,4,S,I,B,target=T)
                self.assertEqual(q["assignment"],direct(S,I,8,B,T))
                self.assertIn(q["status"],("COMPLETE","NO_FEASIBLE"))
                coords=(0,15,16,63,64,79,112,127)
                A=tuple(tuple(coords[i] for i in row) for row in S)
                z=_compile(e,128,64,A,I,B,T,300_000_000,10_000_000,500_000_000,100_000_000,1_000_000,2_000_000,180)
                self.assertEqual(z["assignment"],q["assignment"])
                self.assertEqual(z["forbidden"],q["forbidden"])
                self.assertEqual(z["components"],q["components"])
                count+=1
            self.assertGreaterEqual(count,8)

    def test_w32_parent_relations(self):
        g=model("W32","correlated");d,S=rows(g,45)
        I=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())["palette_indices"][:44]
        for i,j in ((9,23),(41,5),(17,28),(18,33),(25,18),(28,38)):I[i]=j
        B=tuple((i,tuple(j for j in range(51) if j!=I[i])) for i in (1,4,15,35))
        with TemporaryDirectory() as work:
            e=compile_native(work);p=cp(work);v=cv(work);s=cs(work)
            q=wide_block(e,v,s,work,d,g["aP"],S,I,B)
            z=local_block(p,v,s,work,d,g["aP"],S,I,B)
            self.assertEqual(q["status"],"COMPLETE")
            self.assertEqual(q["assignment"],z["assignment"])
            self.assertEqual(q["forbidden"][:16],z["forbidden"])
            self.assertFalse(any(q["forbidden"][16:]))
            self.assertEqual(q["root_counts"],z["root_counts"])
            self.assertEqual(q["anchor_motifs"],z["anchor_motifs"])
            self.assertEqual(q["allowed"],tuple(range(51)))
            q["parent"]={k:z[k] for k in ("work","search","targets","joins","matched","forbidden")}
            record("w32-44",q)

    def test_w33_residual_wide(self):
        g=model("W33","correlated");d,S=rows(g,160);split=g["aP"]
        I0=tuple(next(x for x in incremental()["fixtures"] if x["kind"]=="W33")["palette_indices"][:159])
        I=list(I0)
        for i,p in ((24,3),(44,29),(45,3),(119,10)):I[i]=p
        I=tuple(I)
        with TemporaryDirectory() as work:
            e=compile_native(work);v=cv(work);s=cs(work);c=cc(work)
            base=baseline_witnesses(c,s,d,split,S,I0)
            q=baseline_witnesses(c,s,d,split,S,I)
            self.assertEqual(sum(base["row"]),37)
            self.assertEqual(sum(q["row"]),18)
            self.assertEqual(sum(x==0 for x in q["row"]),35)
            cert0=audit_cover_certificate(d,split,S,I0,base["witnesses"],ORIGINAL_GROUPS,ORIGINAL_COVER)
            cert=audit_cover_certificate(d,split,S,I,q["witnesses"],tuple((x,) for x in PACK),R)
            self.assertEqual(cert0["minimum"],12);self.assertEqual(cert["minimum"],8)
            self.assertEqual(cover_minimum([tuple(sorted(set(a+b)-{159})) for a,b,p in q["witnesses"]])["minimum"],8)
            with self.assertRaises(ArithmeticError):
                audit_cover_certificate(d,split,S,I,q["witnesses"],tuple((x,) for x in PACK[:-1])+( (PACK[0],),),R)
            B=tuple((i,tuple(j for j in range(51) if j!=I[i])) for i in R)
            z=wide_block(e,v,s,work,d,split,S,I,B,timeout=600)
            self.assertIn(z["status"],("COMPLETE","NO_FEASIBLE"))
            z.update(original_assignment=I0,original_witnesses=base["witnesses"],
                     residual_witnesses=q["witnesses"],residual_packing=PACK,residual_cover=R,
                     original_groups=ORIGINAL_GROUPS,original_cover=ORIGINAL_COVER,
                     residual_certificate=cert,original_certificate=cert0)
            if z["status"]=="COMPLETE":
                A=z["assignment"]
                self.assertEqual(sum(a!=b for a,b in zip(I,A)),8)
                self.assertEqual(sum(a!=b for a,b in zip(I0,A)),12)
                self.assertEqual(z["allowed"],tuple(range(51)))
                self.assertEqual(sum(map(sum,z["final_counts"])),0)
                z["minimum_from_incumbent"]=8;z["minimum_from_original"]=12
            record("w33-159",z)


if __name__=="__main__":unittest.main()
