"""Hybrid acceptance: fixed-order parity, credit bounds, resume and budget stops."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from gio_generalized_gq import model
from frontier_c3_compressed_index import geometry_text,w38_model,certificate as compressed
from frontier_c3_incremental import certificate as incremental,native_verify
from frontier_c3_compressed_index import compile_native as compile_verifier
from frontier_c3_batched_palette import native_batch,compile_native as compile_batch
from frontier_c3_hybrid_search import schedule,native,compile_native

ROOT=Path(__file__).resolve().parents[1]/"docs/research/catalog"


def load(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))


def source(g,n):
    t=geometry_text(g,range(n))
    lines=t.splitlines()
    return int(lines[0].split()[1]),tuple(tuple(map(int,s.split())) for s in lines[1:]),t


class FrontierC3Hybrid(unittest.TestCase):
    def test_schedule_credit_and_all_blocked(self):
        order=range(51)
        costs=[10]*51
        z=schedule(order,range(10),costs,35)
        self.assertEqual((z["selected"],z["direct"],z["batch"],z["trials"],z["resumes"],z["completed"]),
                         (10,40,35,4,3,1))
        z=schedule(order,range(51),costs,10000)
        self.assertEqual((z["selected"],z["direct"],z["batch"],z["completed"]),(-1,510,500,0))
        z=schedule(order,range(51),costs,10)
        self.assertEqual((z["selected"],z["completed"]),(-1,1))
        z=schedule(order,(),costs,100)
        self.assertEqual((z["selected"],z["direct"],z["batch"]),(0,10,0))
        z=schedule(order,range(50),costs,1,threshold=51)
        self.assertEqual((z["selected"],z["direct"],z["batch"]),(50,510,0))
        with self.assertRaises(ValueError):
            schedule([0]*51,(),costs,10)

    def test_frozen_operation_ledgers_and_budget(self):
        card=load("frontier-2026-c3-hybrid-search.json")
        masks=load("frontier-2026-c3-batched-palette.json")["observations"]
        I32=load("frontier-2026-c3-magnitude-w32.json")["palette_indices"]
        I33=next(x["palette_indices"] for x in incremental()["fixtures"] if x["kind"]=="W33")
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for obs,fixture in zip(card["observations"],masks):
                kind,n=obs["kind"],obs["old"]
                self.assertEqual((kind,n),(fixture["kind"],fixture["old"]))
                dim,S,_=source(model(kind,"correlated"),n+1)
                I=(I32 if kind=="W32" else I33)[:n]
                F=set(fixture["forbidden"])
                for key in ("ascending","blocked_first"):
                    order=list(range(51)) if key=="ascending" else sorted(range(51),key=lambda j:(j not in F,j))
                    expected=obs[key]
                    chosen=next(j for j in order if j not in F)
                    direct=native(exe,dim,S,"direct",prefix=I,order=order)
                    batch=native(exe,dim,S,"batch",prefix=I,order=order)
                    hybrid=native(exe,dim,S,"hybrid",prefix=I,order=order)
                    for z in (direct,batch,hybrid):
                        self.assertEqual((z["status"],z["selected"]),("COMPLETE",chosen))
                    self.assertEqual(direct["work"],expected["direct_work"])
                    self.assertEqual(direct["trials"],expected["direct_trials"])
                    self.assertEqual(batch["work"],expected["batch_work"])
                    for name,field in (("direct","hybrid_direct"),("batch","hybrid_batch"),
                                       ("work","hybrid_work"),("trials","hybrid_trials"),
                                       ("started","started"),("completed","completed"),("resumes","resumes")):
                        self.assertEqual(hybrid[name],expected[field],(kind,n,key,name))
                    self.assertLessEqual(hybrid["work"],min(2*direct["work"],direct["work"]+batch["work"]))
                    same=native(exe,dim,S,"hybrid",threshold=51,prefix=I,order=order)
                    self.assertEqual((same["selected"],same["work"]),(chosen,direct["work"]))
                    short=native(exe,dim,S,"hybrid",budget=0,prefix=I,order=order)
                    self.assertEqual((short["status"],short["processed"],short["selected"]),("UNKNOWN",n,None))
                    if hybrid["completed"]:
                        exact=native(exe,dim,S,"hybrid",budget=hybrid["work"],prefix=I,order=order)
                        self.assertEqual((exact["status"],exact["selected"]),("COMPLETE",chosen))
                        short=native(exe,dim,S,"hybrid",budget=hybrid["work"]-1,prefix=I,order=order)
                        self.assertEqual((short["status"],short["processed"]),("UNKNOWN",n))
                        self.assertEqual(short["indices"],tuple(I)+(-1,))

    def test_construct_replay_and_independent_sort(self):
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            oracle=compile_verifier(work)["verify"]
            for kind in ("W32","W33"):
                g=model(kind,"correlated")
                n=len(g["flags"])
                dim,S,geo=source(g,n)
                a=native(exe,dim,S,"direct")
                b=native(exe,dim,S,"hybrid")
                self.assertEqual(a["status"],"COMPLETE")
                self.assertEqual(b["status"],"COMPLETE")
                self.assertEqual(a["indices"],b["indices"])
                # W33 is the frozen seed-zero full construction from #875.
                # W32's earlier full witness used a different search method.
                if kind=="W33":
                    self.assertEqual(b["accepted"],n)
                self.assertGreater(b["accepted"],0)
                self.assertLessEqual(b["work"],2*a["work"])
                ids=tuple(i for i,j in enumerate(b["indices"]) if j>=0)
                m=len(ids)
                verified_geo=geometry_text(g,ids)
                verified_indices=tuple(b["indices"][i] for i in ids)
                self.assertEqual(native_verify(oracle,verified_geo,verified_indices,work),
                                 (1,m,m*(m-1)//2,m*(m-1)*(m-2)//6))
            # Small pure-batch whole construction also uses the exact same priority.
            dim,S,_=source(model("W32","correlated"),20)
            a=native(exe,dim,S,"direct")
            b=native(exe,dim,S,"batch")
            self.assertEqual(a["indices"],b["indices"])
            self.assertEqual(b["completed"],20)
            z=native(exe,dim,S,"hybrid",budget=0)
            self.assertEqual((z["status"],z["processed"],z["accepted"]),("UNKNOWN",1,1))

    def test_large_frozen_query_against_parent_mask(self):
        cases=[(model("W34","correlated"),next(x["palette_indices"] for x in incremental()["fixtures"] if x["kind"]=="W34")),
               (w38_model(),compressed()["w38_prefix"]["palette_indices"])]
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            old=compile_batch(work)
            for g,I in cases:
                dim,S,_=source(g,425)
                mask=native_batch(old,dim,S,I[:424])
                self.assertEqual(mask["status"],"COMPLETE")
                # Known certified candidate first; no artificial stress on large fixture.
                order=[I[424]]+[j for j in range(51) if j!=I[424]]
                for mode in ("direct","hybrid","batch"):
                    z=native(exe,dim,S,mode,prefix=I[:424],order=order)
                    self.assertEqual((z["status"],z["selected"]),("COMPLETE",I[424]))
                self.assertIn(I[424],mask["allowed"])
                self.assertEqual(z["pair_keys"],90100)
                self.assertEqual(z["work"],2*mask["pair_keys"]+424+
                                 mask["posting_visits"]+mask["fibre_rows"])


if __name__=="__main__":
    unittest.main()
