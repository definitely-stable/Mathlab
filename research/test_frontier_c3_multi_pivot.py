"""Typed cover theorem, exact mask comparisons and frozen native ledgers."""
import json
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from gio_generalized_gq import model
from frontier_c3_compressed_index import geometry_text,w38_model,certificate as compressed
from frontier_c3_incremental import certificate as incremental
from frontier_c3_w38_verifier import compile_native as compile_verify,native as verify
from frontier_c3_multi_pivot import compile_native,native,residual_weights,covers_four

ROOT=Path(__file__).resolve().parents[1]/"docs/research/catalog"


def load(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))


def source(g,n):
    geo=geometry_text(g,range(n))
    d=int(geo.splitlines()[0].split()[1])
    S=tuple(tuple(map(int,s.split())) for s in geo.splitlines()[1:])
    return d,g["aP"],S,geo


class FrontierC3MultiPivot(unittest.TestCase):
    def test_cover_and_typed_residual(self):
        for S in product(tuple(combinations(range(6),2)),repeat=3):
            U=set().union(*map(set,S))
            for R in combinations(sorted(U),4):
                z=covers_four(S,R)
                self.assertTrue(z)
                self.assertTrue(all(len(set(S[i])&set(R))>=2 for i in z))
        e=(1,3,0,0,2,4,0,0)
        for t in product(range(5),repeat=8):
            # Bounded deterministic sample across all occupancy types.
            if sum(t)%97!=0 and (t[0]*625+t[1]*125+t[2]*25+t[3]*5+t[4])%101:
                continue
            self.assertEqual(residual_weights(t,e,4),
                             (sum((a-b)%5!=0 for a,b in zip(t[:4],e[:4])),
                              sum((a-b)%5!=0 for a,b in zip(t[4:],e[4:]))))
        # Total residual weight <=8 but one typed part exceeds four.
        t=(2,2,1,1,1,0,0,0,0,0,0,0)
        e=(0,0,0,0,1,1,1,1,0,0,0,0)
        # use 2+2 typed slots (split=6): two at positions 4,5 and 6,7
        e=(0,0,0,0,2,1,1,1,0,0,0,0)
        self.assertEqual(residual_weights(t,e,6),(6,2))
        with self.assertRaises(ValueError):
            residual_weights(t,(0,)*12,6)

    def test_frozen_all_pattern_masks_and_ledgers(self):
        C=load("frontier-2026-c3-multi-pivot.json")["observations"]
        I32=load("frontier-2026-c3-magnitude-w32.json")["palette_indices"]
        I33=next(x["palette_indices"] for x in incremental()["fixtures"] if x["kind"]=="W33")
        prior=load("frontier-2026-c3-batched-palette.json")["observations"]
        names=("targets","visits","lookups","typed_reject","pair_pivot","pair_gate")
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for obs,old in zip(C,prior):
                kind,n=obs["kind"],obs["old"]
                self.assertEqual((kind,n),(old["kind"],old["old"]))
                d,cut,S,_=source(model(kind,"correlated"),n+1)
                I=(I32 if kind=="W32" else I33)[:n]
                for mode,field in (("base","baseline"),("multi","multi")):
                    tally=dict.fromkeys(names,0);bad=[]
                    for j in range(51):
                        z=native(exe,d,cut,S,mode,prefix=I,pattern=j)
                        self.assertEqual(z["status"],"COMPLETE")
                        if not z["allowed"]:
                            bad.append(j)
                        for k in names:tally[k]+=z[k]
                    self.assertEqual(bad,old["forbidden"])
                    self.assertEqual(bad,obs["forbidden"])
                    self.assertEqual(tally,{k:obs[field][k] for k in names},(kind,n,mode))
                    short=native(exe,d,cut,S,mode,budget=0,prefix=I,pattern=0)
                    self.assertEqual((short["status"],short["allowed"],short["processed"]),("UNKNOWN",None,n))

    def test_native_construction_and_large_known_query(self):
        with TemporaryDirectory() as work:
            exe=compile_native(work);oracle=compile_verify(work)
            g=model("W33","correlated");d,cut,S,geo=source(g,len(g["flags"]))
            a=native(exe,d,cut,S,"base");b=native(exe,d,cut,S,"multi")
            self.assertEqual((a["status"],b["status"]),("COMPLETE","COMPLETE"))
            self.assertEqual(a["indices"],b["indices"])
            self.assertEqual(b["accepted"],160)
            self.assertEqual(verify(oracle,geo,b["indices"],work,h=4)["status"],"VERIFIED")
            # Verify same candidate on large frozen actual W34 and W38 prefixes.
            cases=[(model("W34","correlated"),next(x["palette_indices"] for x in incremental()["fixtures"] if x["kind"]=="W34")),
                   (w38_model(),compressed()["w38_prefix"]["palette_indices"])]
            for g,I in cases:
                d,cut,S,_=source(g,425)
                a=native(exe,d,cut,S,"base",prefix=I[:424],pattern=I[424])
                b=native(exe,d,cut,S,"multi",prefix=I[:424],pattern=I[424])
                self.assertEqual((a["status"],a["allowed"],b["status"],b["allowed"]),("COMPLETE",True,"COMPLETE",True))
                self.assertEqual(a["targets"],b["targets"])
                self.assertLessEqual(b["visits"],a["visits"])
                # A shorter complete pivot cover need not have fewer surviving
                # residual lookups on every instance; do not assume that monotonicity.
                self.assertLessEqual(b["lookups"],b["visits"])
            with self.assertRaises(ValueError):
                native(exe,8,4,((0,1,2,3),))
            with self.assertRaises(ValueError):
                native(exe,8,4,((0,1,4,5),),prefix=(),pattern=51)


if __name__=="__main__":
    unittest.main()
