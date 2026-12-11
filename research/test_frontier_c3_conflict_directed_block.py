"""Bounded completeness, packing, literal differential, and genuine repair."""
from itertools import product,combinations
from tempfile import TemporaryDirectory
from pathlib import Path
import json
import random
import unittest
from copy import deepcopy

from frontier_c3_conflict_directed_certificate import audit

from frontier_c3_conflict_directed_block import repair,live,witness,residual_sets,disjoint_packing
from frontier_c3_guarded_recoloring import P
from frontier_c3_guarded_recoloring_hosted import frozen_proposal,rows
from frontier_c3_incremental import certificate as incremental
from frontier_c3_anchored_motif_census import compile_native as cc
from frontier_c3_forbidden_spectrum import compile_native as cs
from frontier_c3_w38_verifier import compile_native as cv
from gio_generalized_gq import model
from test_frontier_c3_guarded_recoloring import dense


def dense_min(S,I,d,D,F,T,bound):
    """Independent full restricted Cartesian product, literal subset sums."""
    ids=tuple(sorted(D));best=None;solutions=[]
    for x in product(*(tuple((F[i],)) if i in F else (I[i],)+D[i] for i in ids)):
        A=list(I)
        for i,p in zip(ids,x):A[i]=p
        k=sum(a!=b for a,b in zip(A,I))
        if k>bound or (best is not None and k>best):continue
        if not dense(S,A,d) or any(not dense(S,tuple(A)+(p,),d) for p in T):continue
        if best is None or k<best:best=k;solutions=[]
        solutions.append(tuple(A))
    return best,solutions


def receipt(name,q,S):
    out=Path("frontier-output/conflict-directed");out.mkdir(parents=True,exist_ok=True)
    (out/(name+".json")).write_text(json.dumps(dict(q,supports=S),sort_keys=True,separators=(",",":"))+"\n")
    print("DIRECTED",name,json.dumps({k:q.get(k) for k in ("status","reason","minimum_changes","rounds","nodes","queries","guard_work","event_evals","stage_cache_hits","event_count","allowed","learned_witnesses")}|{"changes":[(i,a,b) for i,(a,b) in enumerate(zip(q["initial_assignment"],q["assignment"] or q["initial_assignment"])) if a!=b],"decisions":{x:sum(t["decision"]==x for t in q["trace"]) for x in ("BRANCH","PACKING_PRUNE","LOCKED_WITNESS","SOLUTION")}}),flush=True)


def rectangles():
    # Two coordinate-disjoint 2x2 rectangles, and an isolated anchor.
    S=[]
    for u in (0,4):
        for p in (u,u+2):
            for l in (10+u,12+u):S.append((p,p+1,l,l+1))
    S.append((8,9,18,19))
    return tuple(S)


class FrontierC3ConflictDirected(unittest.TestCase):
    def test_two_independent_atomic_swaps_and_caps(self):
        S=rectangles();a=P.index((1,3,1,4));b=P.index((3,1,1,4))
        I=(a,b,a,a)*2;D={0:(b,),1:(a,),4:(b,),5:(a,)};F={0:b,4:b}
        self.assertTrue(dense(S,I,20))
        self.assertEqual(dense_min(S,I,20,D,F,(0,),4)[0],4)
        with TemporaryDirectory() as work:
            s,v,c=cs(work),cv(work),cc(work)
            q=repair(s,v,c,work,20,10,S,I,D,forced=F,max_changes=4)
            self.assertEqual(q["status"],"COMPLETE")
            self.assertEqual(q["minimum_changes"],4)
            self.assertEqual(q["assignment"],(b,a,a,a)*2)
            self.assertEqual(tuple(x["result"] for x in q["rounds"]),("EXHAUSTED","EXHAUSTED","FOUND"))
            self.assertTrue(all(dense(S,q["assignment"]+(j,),20) for j in range(51)))
            self.assertEqual(repair(s,v,c,work,20,10,S,I,D,forced=F,max_changes=3)["status"],"NO_FEASIBLE")
            locked=repair(s,v,c,work,20,10,S,I,{0:(b,),4:(b,)},forced=F)
            self.assertEqual(locked["status"],"NO_FEASIBLE")
            for kw in (dict(node_cap=0),dict(query_cap=0),dict(work_cap=0)):
                z=repair(s,v,c,work,20,10,S,I,D,forced=F,**kw)
                self.assertEqual(z["status"],"UNKNOWN");self.assertIsNone(z["assignment"])
            self.assertEqual(repair(s,v,c,work,20,10,S,I,D,forced=F,node_cap=q["nodes"])["assignment"],q["assignment"])
            self.assertEqual(repair(s,v,c,work,20,10,S,I,D,forced=F,node_cap=q["nodes"]-1)["status"],"UNKNOWN")
            self.assertEqual(audit(20,10,S,I,q)["exhausted_rounds"],2)
            negative=repair(s,v,c,work,20,10,S,I,D,forced=F,max_changes=3)
            self.assertEqual(audit(20,10,S,I,negative)["exhausted_rounds"],2)
            # Even consistent node counts cannot hide an omitted branch.
            bad=deepcopy(negative);rows=list(bad["trace"])
            idx=next(j for j,t in enumerate(rows) if t["bound"]==3 and len(t["changes"])==3)
            rows.pop(idx);bad["trace"]=rows;bad["nodes"]-=1
            bad["rounds"][1]["nodes"]-=1
            with self.assertRaises(ArithmeticError):audit(20,10,S,I,bad)
            bad=deepcopy(q);t=next(t for t in bad["trace"] if "packing" in t and t["packing"])
            t["packing"]=tuple(t["packing"])+(t["packing"][0],)
            with self.assertRaises(ArithmeticError):audit(20,10,S,I,bad)
            receipt("two-atomic-swaps",q,S)
        A=list(I);A[0]=b;A[4]=b
        w1=witness((0,3),(1,2));w2=witness((4,7),(5,6))
        self.assertTrue(live(S,A,w1));self.assertTrue(live(S,A,w2))
        rr=residual_sets((w1,w2),F,D,8)
        self.assertEqual(tuple(x[0] for x in disjoint_packing(rr)),((1,),(5,)))

    def test_dense_restricted_differential(self):
        rng=random.Random(960);pool=[a+b for a in combinations(range(4),2) for b in combinations(range(4,8),2)]
        tested=0
        with TemporaryDirectory() as work:
            s,v,c=cs(work),cv(work),cc(work)
            for _ in range(18):
                S=tuple(rng.sample(pool,8));I=tuple(rng.randrange(51) for _ in range(7))
                if not dense(S,I,8):continue
                ids=rng.sample(range(7),3)
                D={i:tuple(sorted(rng.sample([j for j in range(51) if j!=I[i]],2))) for i in ids}
                F={ids[0]:D[ids[0]][0]};T=tuple(rng.sample(range(51),3))
                k,sol=dense_min(S,I,8,D,F,T,3)
                q=repair(s,v,c,work,8,4,S,I,D,forced=F,target=T,max_changes=3)
                self.assertEqual(q["status"],"COMPLETE" if sol else "NO_FEASIBLE")
                if sol:
                    self.assertEqual(q["minimum_changes"],k);self.assertIn(q["assignment"],sol)
                self.assertEqual(audit(8,4,S,I,q)["status"],"VALID_LOWER_BOUND")
                tested+=1
        self.assertGreaterEqual(tested,8)

    def test_real_w33_minimum(self):
        g=model("W33","correlated");d,S=rows(g,80)
        I=tuple(next(x for x in incremental()["fixtures"] if x["kind"]=="W33")["palette_indices"][:79])
        # ALL old owners and ALL nonbaseline palette values are available.
        # Two disjoint literal anchor witnesses force >=2 changes globally.
        D={i:tuple(j for j in range(51) if j!=v) for i,v in enumerate(I)}
        with TemporaryDirectory() as work:
            s,v,c=cs(work),cv(work),cc(work)
            q=repair(s,v,c,work,d,g["aP"],S,I,D,max_changes=2)
            self.assertEqual(q["status"],"COMPLETE")
            self.assertEqual(q["minimum_changes"],2)
            self.assertEqual(tuple((i,v) for i,v in enumerate(q["assignment"]) if v!=I[i]),((20,0),(26,0)))
            self.assertEqual(len(q["trace"][0]["packing"]),2)
            self.assertEqual(tuple(x[0] for x in q["trace"][0]["packing"]),
                             ((20,21,23,47,64),(26,65,67,70,78)))
            self.assertEqual(sum(q["final_row"]),0)
            self.assertEqual(q["allowed"],tuple(range(51)))
            self.assertEqual(q["initial_row"].count(1),2)
            self.assertEqual(audit(d,g["aP"],S,I,q)["exhausted_rounds"],q["minimum_changes"])
            receipt("w33-79",q,S)

    def test_real_w38_forced_minimum(self):
        g,d,S,I,moves,c0=frozen_proposal()
        D={i:tuple(j for j in range(51) if j!=v) for i,v in enumerate(I)}
        D[335]=(31,)
        with TemporaryDirectory() as work:
            s,v,c=cs(work),cv(work),cc(work)
            q=repair(s,v,c,work,d,g["aP"],S,I,D,forced={335:31},max_changes=2)
            self.assertEqual(q["status"],"COMPLETE")
            self.assertEqual(q["minimum_changes"],2)
            self.assertEqual((q["assignment"][335],q["assignment"][42]),(31,2))
            self.assertEqual(q["allowed"],tuple(range(51)))
            self.assertEqual(q["rounds"][0]["result"],"EXHAUSTED")
            self.assertEqual(q["trace"][1]["owners"],(42,43,336))
            self.assertEqual(len(q["domains"]),768)
            self.assertTrue(any(w[0]+w[1]==(42,336,43,335) or set(w[0]+w[1])=={42,43,335,336}
                                for w in q["learned_witnesses"]))
            self.assertEqual(audit(d,g["aP"],S,I,q)["exhausted_rounds"],1)
            receipt("w38-768",q,S)


if __name__=="__main__":unittest.main()
