"""Generalized exact compiler: signed classes, high arity, projection regressions."""
from itertools import combinations,product
from tempfile import TemporaryDirectory
from pathlib import Path
from math import prod
import json
import unittest
from copy import deepcopy
from frontier_c3_generalized_sparse_obstruction import (classes,compile_sparse,audit_witnesses,
    project_classes,high_rank_oracle,essential,four_counts,qualify,improve_box,sequential_samples)
from frontier_c3_three_anchor_obstruction import (compile_native as cp,projected,structural,encode)
from frontier_c3_anchored_motif_census import compile_native as cc
from frontier_c3_w38_verifier import compile_native as cv
from frontier_c3_forbidden_spectrum import compile_native as cs
from frontier_c3_guarded_recoloring_hosted import rows
from frontier_c3_incremental import certificate as incremental
from frontier_c3_w38_progressive import frozen
from gio_generalized_gq import model
from test_frontier_c3_guarded_recoloring import dense
from test_frontier_c3_minimal_cover import ROOT


class FrontierC3GeneralizedSparse(unittest.TestCase):
    def test_classes_and_six_cycle(self):
        self.assertEqual([len(classes(k)) for k in range(1,9)],[2,8,25,70,180,432,973,2060])
        S=tuple((min(i,(i+1)%6),max(i,(i+1)%6),6+min(i,(i+1)%6),6+max(i,(i+1)%6)) for i in range(6))
        S=tuple(S[i] for i in (1,3,5,0,2,4))
        with TemporaryDirectory() as work:
            c=cc(work)
            for k in (4,5,6):
                I=(0,)*(6-k);q=compile_sparse(c,12,6,S,I)
                self.assertEqual(q["status"],"COMPLETE")
                C=q["counts"];E,raw=essential(C,k)
                self.assertIn(tuple(51*j for j in range(k)),E)
                self.assertEqual(audit_witnesses(12,S,I,C,q["witnesses"]),q["tuples"])
                self.assertFalse(dense(S,(0,)*6,12))
                for j in range(k):
                    T=S[:6-k+j]+S[6-k+j+1:]
                    self.assertTrue(dense(T,(0,)*5,12))
                # All lower active ranks absent in this cycle.
                self.assertFalse(any(raw[:k-1]))
                self.assertEqual(high_rank_oracle(12,6,S,I,C)["status"],"COMPLETE")
                if k==4:
                    a=four_counts(E)
                    self.assertEqual(a["counts"][2],51**4)
                    self.assertLess(a["counts"][3],a["counts"][2])
                for cap,x in (("event_cap",q["events"]),("work_cap",q["work"]),
                              ("target_cap",q["targets"]),("tuple_cap",q["tuples"])):
                    if x:
                        self.assertEqual(compile_sparse(c,12,6,S,I,**{cap:x-1})["status"],"UNKNOWN")
                # For rank6: verify every represented tuple witness and
                # explicitly enumerate selected 2**6 assignments.
                T={key:dict(v) for key,v in C}
                for ps in product((0,17),repeat=k):
                    bad=any(T[m,s,t].get(encode(tuple(ps[j] for j in range(k) if m>>j&1)),0)
                            for m,s,t in T)
                    self.assertEqual(not bad,dense(S,I+ps,12))
            # Same six-cycle with two isolated anchors and exact
            # 128-coordinate boundary remapping; exercise k=8 envelope.
            coords=(0,15,16,31,32,63,64,79,80,95,96,127)
            U=tuple(tuple(coords[i] for i in s) for s in S)+((2,3,66,67),(4,5,68,69))
            z=compile_sparse(c,128,64,U,())
            self.assertEqual(z["status"],"COMPLETE")
            self.assertEqual(project_classes(z["counts"],tuple(range(6))),C)
            self.assertTrue(all(not row for (m,s,t),row in z["counts"] if m&192))
            self.assertEqual(audit_witnesses(128,U,(),z["counts"],z["witnesses"]),z["tuples"])
            print("RANK6",json.dumps(dict(cells=q["tuples"],mass=q["matched"],
                      wide8_cells=z["tuples"],wide8_classes=len(z["counts"]),
                      peak_half=z["peak_half"])),flush=True)

    def test_genuine_four(self):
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
        out=Path("frontier-output/generalized-sparse");out.mkdir(parents=True,exist_ok=True)
        with TemporaryDirectory() as work:
            c,v,p,sp=cc(work),cv(work),cp(work),cs(work)
            for name,d,split,S,I in cases:
                q=qualify(c,v,work,d,split,S,I)
                self.assertEqual(q["status"],"COMPLETE",name)
                self.assertEqual(len(q["counts"]),70)
                n=len(I);projections=[]
                for subset in combinations(range(4),3):
                    U=S[:n]+tuple(S[n+j] for j in subset)
                    z=projected(p,d,split,U,I) if n<=160 else structural(c,d,split,U,I)
                    self.assertEqual(z["status"],"COMPLETE")
                    self.assertEqual(project_classes(q["counts"],subset),z["counts"])
                    projections.append(dict(subset=subset,method="projected" if n<=160 else "structural",
                                            matched=sum(c for key,row in z["counts"] for i,c in row)))
                z=high_rank_oracle(d,split,S,I,q["counts"])
                self.assertEqual(z["status"],"COMPLETE",name);self.assertEqual(z["classes"],10)
                q["projections"]=projections;q["high_rank_oracle"]=z
                expected={"w32-41":((1445850,990463,951141,950536),(61,451,1421,605,0,0),7056),
                          "w33-156":((1669536,1090187,1073167,1073167),(57,490,549,0,0,0),13248),
                          "w38-425":((6375000,5904639,5895234,5895234),(3,194,191,0,0,0),734160)}[name]
                self.assertEqual(q["analysis"]["counts"],expected[0])
                self.assertEqual(q["essential_by_rank"],expected[1])
                seeds={"w32-41":((5,),(5,17,19,23,26,29,38,39,42,43,46,47,48),
                       (1,4,6,7,8,9,14,21,27,28,37,40,46),
                       (0,2,4,5,11,12,15,23,25,29,30,32,35,36,38,39,45,47)),
                       "w33-156":((44,),(2,9,10,27,29,32,33,34,39,47,50),
                       (2,7,8,11,14,15,17,18,19,22,23,25,27,30,33,35,38,39,48,49),
                       (0,1,3,6,10,11,14,15,17,21,25,26,33,34,36,37,38,40,42,44,45,49,50)),
                       "w38-425":((0,1,2,3,4,6,7,9,10,12,13,14,16,17,19,20,22,24,25,26,27,29,30,32,34,35,36,37,38,39,40,42,44,46,47,48,49,50),
                       (0,1,3,5,6,8,9,11,12,13,14,16,17,19,20,22,24,25,26,29,32,34,35,36,37,41,43,44,45,46,48),
                       (0,2,4,7,9,10,12,15,18,19,22,23,24,27,28,29,30,31,32,33,34,36,38,39,40,41,42,43,44,45,46,47,48,49,50),())}
                E,_=essential(q["counts"],4)
                D=improve_box(E,4,q["box"]["domains"],seeds=(seeds[name],))
                q["box"]["initial_lower"]=q["box"]["lower"]
                q["box"]["domains"]=D;q["box"]["lower"]=prod(map(len,D))
                self.assertGreaterEqual(q["box"]["lower"],expected[2])
                ps=[q["analysis"]["first"],tuple(d[0] for d in D),tuple(d[-1] for d in D)]
                w=q["analysis"]["essential_four_witness"]
                if w is not None:ps.append(w)
                q["sequential"]=sequential_samples(sp,d,S,I,q["counts"],ps)
                self.assertEqual(q["sequential"]["status"],"COMPLETE")
                obj=json.loads(json.dumps(q))
                self.assertEqual(audit_witnesses(d,S,I,obj["counts"],obj["witnesses"]),q["tuples"])
                bad=deepcopy(obj);row=next(row for key,row in bad["counts"] if row)
                row[0][0]=-1
                with self.assertRaises(ArithmeticError):audit_witnesses(d,S,I,bad["counts"],bad["witnesses"])
                bad=deepcopy(obj);row=next(row for key,row in bad["witnesses"] if row)
                row[0][1][0]=row[0][2][0]
                with self.assertRaises(ArithmeticError):audit_witnesses(d,S,I,bad["counts"],bad["witnesses"])
                self.assertGreater(q["box"]["lower"],0)
                self.assertLessEqual(q["box"]["lower"],q["box"]["upper"])
                self.assertEqual(q["witness_checks"],q["tuples"])
                self.assertEqual(q["analysis"]["counts"],tuple(sorted(q["analysis"]["counts"],reverse=True)))
                (out/(name+".json")).write_text(json.dumps(q,sort_keys=True,separators=(",",":"))+"\n")
                print("SPARSE",name,json.dumps({key:q[key] for key in ("events","work","targets","tuples","matched",
                        "outside_reject","private_reject","half_rows","probes","peak_half","raw_by_rank","essential_by_rank",
                        "analysis","box","high_rank_oracle","projections")}|{"samples":len(q["sequential"]["samples"]),
                        "sequential_work":sum(x["work"] for x in q["sequential"]["samples"])}),flush=True)


if __name__=="__main__":unittest.main()
