"""Complete mask equivalence, literal witnesses and strict budget falsifiers."""
from itertools import combinations
from math import comb
from tempfile import TemporaryDirectory
import unittest

from gio_generalized_gq import model
from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import Prefix, certificate as prior, native_verify
from frontier_c3_compressed_index import (geometry_text,w38_model,certificate as compressed,
                                         compile_native as compile_verifier)
from frontier_c3_batched_palette import (forbidden,frozen_prefix,compile_native,native_batch,
                                        BatchBudgetExceeded)

P=palette()


def source_rows(g,n):
    z=geometry_text(g,range(n)).splitlines()
    return int(z[0].split()[1]),tuple(tuple(map(int,x.split())) for x in z[1:])


def literal_mask(dim,S,I):
    """Independent full old pair/triple index with exact radix-five integers."""
    power=[5**j for j in range(dim)]
    def add(x,s,p):
        for c,b in zip(s,p):
            a=x//power[c]%5
            x+=((a+b)%5-a)*power[c]
        return x
    n=len(I)
    cols=[add(0,s,P[j]) for s,j in zip(S,I)]
    pairs=[]
    triples=set()
    for i,j in combinations(range(n),2):
        v=add(cols[i],S[j],P[I[j]])
        pairs.append(v)
        for k in range(j+1,n):
            triples.add(add(v,S[k],P[I[k]]))
    pset=set(pairs)
    if len(pset)!=comb(n,2) or len(triples)!=comb(n,3):
        raise AssertionError("independent prefix invariant failed")
    return tuple(j for j,p in enumerate(P)
                 if any(add(v,S[-1],p) in pset for v in cols)
                 or any(add(v,S[-1],p) in triples for v in pairs))


def check_witness(prefix,S,j,w):
    a,b=w
    assert len(a)==len(b) and set(a).isdisjoint(b) and len(set(a+b))==2*len(a)
    new=b[-1]
    assert new not in prefix.columns
    v=[0]*prefix.dim
    for c,x in zip(S,P[j]):
        v[c]=x
    def col(i): return v if i==new else prefix.columns[i]
    assert all((sum(col(i)[c] for i in a)-sum(col(i)[c] for i in b))%5==0
               for c in range(prefix.dim))


class FrontierC3BatchedPalette(unittest.TestCase):
    def test_literal_small_all_patterns_and_budget(self):
        for kind in ("W32","W33"):
            dim,S=source_rows(model(kind,"correlated"),19)
            A=Prefix(dim)
            I=[]
            for i,s in enumerate(S):
                x=frozen_prefix(dim,S[:i],I)
                z=forbidden(x,i,s)
                expected=tuple(j for j,p in enumerate(P) if not A.candidate(i,s,p)["accepted"])
                self.assertEqual(z["forbidden"],expected)
                self.assertEqual(set(z["allowed"])|set(expected),set(range(51)))
                self.assertLessEqual(z["max_fibre"],125)
                for j,w in z["witnesses"].items():
                    check_witness(x,s,j,w)
                self.assertTrue(z["allowed"])
                j=z["allowed"][0];I.append(j)
                self.assertTrue(A.append(i,s,P[j])["accepted"])
            with self.assertRaises(BatchBudgetExceeded):
                forbidden(frozen_prefix(dim,S[:18],I[:18]),18,S[18],budget=0)
        # A pair whose outside projection is zero and whose support is S.
        S=((0,1,2,3),(0,1,4,5),(6,7,8,9),(2,3,4,5))
        I=(P.index((1,1,1,1)),P.index((4,4,3,3)),P.index((1,1,1,1)))
        x=frozen_prefix(10,S[:-1],I)
        self.assertIn((0,0,1,1,3,3,0,0,0,0),x.pairs)
        self.assertEqual(forbidden(x,3,S[-1])["forbidden"],literal_mask(10,S,I))
        with self.assertRaises(ValueError):
            forbidden(x,3,S[0])
        with self.assertRaises(ValueError):
            frozen_prefix(10,[S[0],S[0]],[0,0])

    def test_native_full_masks_on_frozen_w32_w33(self):
        import json
        from pathlib import Path
        root=Path(__file__).resolve().parents[1]
        a=json.loads((root/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())
        b=next(f for f in prior()["fixtures"] if f["kind"]=="W33")
        cases=[("W32",44,a["palette_indices"],
                (0,1,2,3,4,5,7,10,12,15,18,19,20,22,24,25,27,28,29,30,32,33,34,37,43,45,48,49,50)),
               ("W33",79,b["palette_indices"],(25,27)),
               ("W33",159,b["palette_indices"],
                (3,4,5,6,8,9,10,11,12,15,17,19,20,21,22,23,24,25,29,31,33,35,37,38,41,43,45))]
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for kind,n,I,expected in cases:
                dim,S=source_rows(model(kind,"correlated"),n+1)
                mask=literal_mask(dim,S,I[:n])
                self.assertEqual(mask,expected)
                z=native_batch(exe,dim,S,I[:n])
                self.assertEqual(z["status"],"COMPLETE")
                self.assertEqual(z["forbidden"],mask)
                self.assertIn(I[n],z["allowed"])
                self.assertEqual(z["max_fibre"],2)
                self.assertEqual(set(z["witnesses"]),set(mask))
                if n<=79:
                    q=forbidden(frozen_prefix(dim,S[:-1],I[:n]),n,S[-1])
                    self.assertEqual(q["forbidden"],mask)
                    self.assertEqual(q["posting_visits"],z["posting_visits"])
                    self.assertEqual(q["projection_keys"],z["projection_keys"])
                self.assertEqual(native_batch(exe,dim,S,I[:n],0)["status"],"UNKNOWN")

    def test_large_bounded_native_and_independent_sort(self):
        cases=[(model("W34","correlated"),next(f["palette_indices"] for f in prior()["fixtures"] if f["kind"]=="W34")),
               (w38_model(),compressed()["w38_prefix"]["palette_indices"])]
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            oracle=compile_verifier(work)["verify"]
            for g,I in cases:
                n=424
                dim,S=source_rows(g,n+1)
                z=native_batch(exe,dim,S,I[:n])
                self.assertEqual(z["status"],"COMPLETE")
                self.assertIn(I[n],z["allowed"])
                geo=geometry_text(g,range(n+1))
                self.assertEqual(native_verify(oracle,geo,tuple(I[:n])+ (z["allowed"][0],),work),
                                 (1,425,90100,12704100))
                if z["forbidden"]:
                    import subprocess
                    with self.assertRaises(subprocess.CalledProcessError):
                        native_verify(oracle,geo,tuple(I[:n])+(z["forbidden"][0],),work)


if __name__=="__main__":
    unittest.main()
