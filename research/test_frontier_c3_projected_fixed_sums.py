"""Literal and structural differential, cross-word GF5, genuine W33 qualification."""
from itertools import combinations,product
from tempfile import TemporaryDirectory
from pathlib import Path
import json
import random
import unittest
from frontier_c3_projected_fixed_sums import compile_native,compile_blocks,qualify
from frontier_c3_exact_transversal_block import compile_native as old_compile,compile_blocks as old_blocks
from frontier_c3_guarded_recoloring import P
from frontier_c3_guarded_recoloring_hosted import rows
from frontier_c3_exceptional_mass import compile_native as ce,event_census
from frontier_c3_forbidden_spectrum import compile_native as cs
from frontier_c3_w38_verifier import compile_native as cv
from frontier_c3_incremental import certificate as incremental
from gio_generalized_gq import model
from test_frontier_c3_guarded_recoloring import dense
from test_frontier_c3_minimal_cover import ROOT


def literal(S,I,d,B,T):
    for v in product(*(D for i,D in B)):
        A=list(I)
        for (i,D),p in zip(B,v):A[i]=p
        if dense(S,A,d) and all(dense(S,tuple(A)+(p,),d) for p in T):return tuple(A)
    return None


def receipt(name,q,**extra):
    out=Path("frontier-output/projected-fixed-sums");out.mkdir(parents=True,exist_ok=True)
    (out/(name+".json")).write_text(json.dumps(dict(q,**extra),sort_keys=True,separators=(",",":"))+"\n")
    print("PROJECTED",name,json.dumps(dict(status=q["status"],block=q.get("block"),
          rows=q.get("rows"),joins=q.get("joins"),work=q.get("work"),search=q.get("search"),
          initial_mass=sum(map(sum,q.get("initial_counts",()))),final_mass=sum(map(sum,q.get("final_counts",()))),
          allowed=q.get("allowed"),changes=[(i,x,y) for i,(x,y) in enumerate(zip(q.get("initial_assignment",()),q.get("assignment") or ())) if x!=y])),flush=True)


class FrontierC3Projected(unittest.TestCase):
    def test_literal_and_parent_differential(self):
        rng=random.Random(974);pool=[a+b for a in combinations(range(4),2) for b in combinations(range(4,8),2)]
        with TemporaryDirectory() as work:
            exe=compile_native(work);old=old_compile(work)
            for _ in range(24):
                S=tuple(rng.sample(pool,8));I=tuple(rng.randrange(51) for _ in range(7))
                B=tuple((i,tuple(sorted(rng.sample([j for j in range(51) if j!=I[i]],2))))
                        for i in sorted(rng.sample(range(7),4)))
                for T in ((),tuple(sorted(rng.sample(range(51),3))),tuple(range(51))):
                    q=compile_blocks(exe,8,4,S,I,(B,),target=T)
                    self.assertEqual(q["status"],"COMPLETE")
                    self.assertEqual(q["assignment"],literal(S,I,8,B,T))
                z=old_blocks(old,8,4,S,I,(B,))
                self.assertEqual(q["assignment"],z["assignment"])
                self.assertEqual(q["rows"][0]["forbidden"],z["rows"][0]["forbidden"])

    def test_cross_word_and_constant_and_caps(self):
        S=((0,1,6,7),(0,1,8,9),(2,3,6,7),(2,3,8,9),(4,5,10,11))
        coord=(0,15,16,31,32,41,42,63,64,79,80,83)
        A=tuple(tuple(coord[c] for c in s) for s in S)
        a=P.index((1,3,1,4));b=P.index((3,1,1,4));I=(a,b,a,a)
        B=((0,(b,)),(1,(a,)))
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            q=compile_blocks(exe,84,42,A,I,(((0,(b,)),),B))
            self.assertEqual(q["assignment"],(b,a,a,a));self.assertFalse(q["rows"][0]["found"])
            self.assertEqual(q["assignment"],literal(A,I,84,B,range(51)))
            self.assertEqual(compile_blocks(exe,84,42,A,(a,)*4,((),))["rows"][0]["forbidden"][0],1)
            for key,cap in (("sum_cap",q["rows"][0]["fixed"]),("join_cap",q["joins"]),("work_cap",q["work"]),("search_cap",q["search"]),
                            ("key_cap",max(max(row["targets"],row["peak_differences"]) for row in q["rows"]))):
                if cap:
                    self.assertEqual(compile_blocks(exe,84,42,A,I,(((0,(b,)),),B),**{key:cap-1})["status"],"UNKNOWN")
                    self.assertEqual(compile_blocks(exe,84,42,A,I,(((0,(b,)),),B),**{key:cap})["assignment"],q["assignment"])
            T=((0,1,4,5),(0,1,6,7),(2,3,4,5),(2,3,6,7))
            z=compile_blocks(exe,8,4,T,(0,0,0),((),),target=(0,))
            self.assertIsNone(z["assignment"]);self.assertEqual(z["rows"][0]["forbidden"][0],1)
            self.assertEqual(compile_blocks(exe,8,4,T,(0,0,0),((),),target=())["assignment"],(0,0,0))

    def test_w32_parent_exact_relations(self):
        g=model("W32","correlated");d,S=rows(g,45)
        I=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())["palette_indices"][:44]
        for i,j in ((9,23),(41,5),(17,28),(18,33),(25,18),(28,38)):I[i]=j
        B=tuple((i,tuple(j for j in range(51) if j!=I[i])) for i in (1,4,15,35))
        with TemporaryDirectory() as work:
            exe=compile_native(work);old=old_compile(work);v=cv(work);s=cs(work)
            q=qualify(exe,v,s,work,d,g["aP"],S,I,(B,),timeout=300)
            p=old_blocks(old,d,g["aP"],S,I,(B,),timeout=300)
            self.assertEqual(q["status"],"COMPLETE")
            self.assertEqual(q["assignment"],p["assignment"])
            self.assertEqual(q["rows"][0]["forbidden"],p["rows"][0]["forbidden"])
            self.assertEqual(q["rows"][0]["values"],(14,4,8,8))
            self.assertEqual(q["allowed"],tuple(range(51)))
            receipt("w32-44",q,parent=p)

    def test_w33_159_target_and_lower_bound(self):
        g=model("W33","correlated");d,S=rows(g,160)
        I=tuple(next(x for x in incremental()["fixtures"] if x["kind"]=="W33")["palette_indices"][:159])
        packing=((3,(24,104),(80,142,146)),(4,(25,138),(26,65,67)),
                 (5,(34,63),(89,110,156)),(6,(11,19),(8,23,154)),
                 (8,(6,119),(4,113,152)),(9,(36,44),(30,94,131)),
                 (9,(53,157),(45,117,122)),(21,(114,115),(33,109,147)),
                 (23,(46,148),(22,68,151)),(33,(51,73),(21,32,35)),
                 (45,(42,78),(47,136,153)))
        with TemporaryDirectory() as work:
            exe=compile_native(work);v=cv(work);s=cs(work);ev=ce(work)
            E=event_census(ev,d,g["aP"],S,I)
            self.assertEqual(E["exact_mass"],37)
            self.assertEqual(sum(bool(a+b) for a,b in E["counts"]),27)
            self.assertTrue({(p,3,a,b) for p,a,b in packing}<=set(E["events"]))
            self.assertEqual(len(set(i for p,a,b in packing for i in a+b)),55)
            W=tuple((a,b) for p,k,a,b in E["events"] if p==3)
            self.assertEqual(len(W),2)
            self.assertFalse(set(W[0][0]+W[0][1])&set(W[1][0]+W[1][1]))
            B=tuple((i,tuple(j for j in range(51) if j!=I[i])) for i in (24,47))
            q=qualify(exe,v,s,work,d,g["aP"],S,I,(B,),target=(3,),timeout=300)
            self.assertEqual(q["status"],"COMPLETE")
            self.assertIn(3,q["allowed"])
            self.assertEqual(sum(a!=b for a,b in zip(I,q["assignment"])),2)
            # Independently check stronger structural tau=12, as also
            # reported by parallel #916. Ten disjoint single-edge groups
            # and one 3-edge group with empty intersection require 10+2.
            H={tuple(sorted(a+b)) for p,k,a,b in E["events"]}
            groups=(((34,63,89,110,156),),((8,11,19,23,154),),
                    ((4,6,113,119,152),),((30,36,44,94,131),),
                    ((33,109,114,115,147),),((22,46,68,148,151),),
                    ((45,60,62,70,120),),((21,32,35,51,73),),
                    ((24,128,134,143,145),),((42,47,78,136,153),),
                    ((25,26,65,67,138),(26,50,77,98,158),(28,64,75,138,158)))
            used=set()
            for group in groups:
                self.assertTrue(set(group)<=H)
                U=set().union(*map(set,group))
                self.assertFalse(used&U);used|=U
            self.assertFalse(set.intersection(*map(set,groups[-1])))
            cover=(8,21,24,26,34,44,45,46,64,109,119,136)
            self.assertTrue(all(set(cover)&set(e) for e in H))
            self.assertEqual(len(cover),12)
            receipt("w33-159",q,packing=packing,target_witnesses=W,baseline_events=E["events"],
                    cover_groups=groups,structural_cover=cover,structural_minimum=12)
            # Same full four-owner rectangle and 35 target bins as exact
            # structural sibling #916 artifact 16526545238.
            R=(24,44,45,119);B=tuple((i,tuple(j for j in range(51) if j!=I[i])) for i in R)
            target=(0,1,2,3,7,8,10,12,13,14,16,18,20,22,24,25,26,27,28,30,31,32,34,36,38,39,40,41,42,44,46,47,48,49,50)
            z=qualify(exe,v,s,work,d,g["aP"],S,I,(B,),target=target,timeout=300)
            self.assertEqual(z["status"],"COMPLETE")
            self.assertEqual(z["rows"][0]["values"],(3,29,3,10))
            self.assertEqual(z["rows"][0]["forbidden"],(0,43,49,169,42,255,666,354,34,125,355,53,128,5,1956,0))
            self.assertEqual(z["allowed"],target)
            self.assertEqual(sum(map(sum,z["final_counts"])),18)
            receipt("w33-159-matched",z,structural_reference=dict(head="20e9cf6384ea3bd9338425371056f09e234b8ac8",
                    artifact=16526545238,old_events=1255252,anchor_events=362489,
                    nodes=12850054,scans=64451173,work=2099835,targets=8212,joins=385708,matched=4435))


if __name__=="__main__":unittest.main()
