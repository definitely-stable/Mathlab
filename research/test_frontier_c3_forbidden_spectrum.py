"""Independent literal GF5 census, prefix-overlap identity and genuine GQ tests."""
from itertools import combinations
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

from gio_generalized_gq import model
from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import certificate as incremental
from frontier_c3_compressed_index import geometry_text
from frontier_c3_w38_progressive import frozen
from frontier_c3_batched_palette import compile_native as compile_batch, native_batch
from frontier_c3_forbidden_spectrum import compile_native, spectrum

P=palette()
ROOT=Path(__file__).resolve().parents[1]


def rows(g,n):
    lines=geometry_text(g,range(n)).splitlines()
    return int(lines[0].split()[1]),tuple(tuple(map(int,x.split())) for x in lines[1:])


def literal(dim,S,I):
    """Independent exact radix-five old subset dictionaries; count RAW and disjoint hits."""
    power=[5**j for j in range(dim)]
    def add(x,s,p):
        for c,b in zip(s,p):
            a=x//power[c]%5
            x+=((a+b)%5-a)*power[c]
        return x
    n=len(I)
    C=[add(0,s,P[j]) for s,j in zip(S,I)]
    singles=dict(zip(C,range(n)))
    pairs={}
    triples={}
    for i,j in combinations(range(n),2):
        v=add(C[i],S[j],P[I[j]])
        pairs[v]=(i,j)
        for k in range(j+1,n):
            triples[add(v,S[k],P[I[k]])]=(i,j,k)
    if (len(singles),len(pairs),len(triples))!=(n,comb(n,2),comb(n,3)):
        raise AssertionError("independent prefix invariant failed")
    out=[];raw=[]
    for p in P:
        m2=m3=h3=0
        for c,i in singles.items():
            Q=pairs.get(add(c,S[-1],p))
            if Q is not None:
                assert i not in Q
                m2+=1
        for v,A in pairs.items():
            Q=triples.get(add(v,S[-1],p))
            if Q is not None:
                h3+=1
                if set(A).isdisjoint(Q):
                    m3+=1
                else:
                    assert len(set(A).intersection(Q))==1
        out.append((m2,m3));raw.append(h3)
    return tuple(out),tuple(raw)


class FrontierC3ForbiddenSpectrum(unittest.TestCase):
    def test_exact_counts_raw_overlap_and_mask(self):
        w32=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())
        w33=next(x for x in incremental()["fixtures"] if x["kind"]=="W33")
        cases=[("W32",44,w32["palette_indices"]),("W33",79,w33["palette_indices"]),
               ("W33",159,w33["palette_indices"])]
        with TemporaryDirectory() as work:
            exe=compile_native(work);batch=compile_batch(work)
            for kind,n,I in cases:
                dim,S=rows(model(kind,"correlated"),n+1)
                expected,raw=literal(dim,S,I[:n])
                z=spectrum(exe,dim,S,I[:n])
                self.assertEqual(z["status"],"COMPLETE")
                self.assertEqual(z["counts"],expected)
                self.assertEqual(raw,tuple(b+(n-3)*a for a,b in expected))
                self.assertTrue(z["forbidden"])
                self.assertIn(I[n],z["allowed"])
                self.assertEqual(z["forbidden"],native_batch(batch,dim,S,I[:n])["forbidden"])
                print("SPECTRUM",kind,n,"forbidden",len(z["forbidden"]),
                      "M2",z["total2"],"M3",z["total3"],"counts",z["counts"],flush=True)

    def test_empty_overlap_and_budget(self):
        S=((0,1,2,3),(0,1,4,5),(6,7,8,9),(2,3,4,5))
        I=(P.index((1,1,1,1)),P.index((4,4,3,3)),P.index((1,1,1,1)))
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for n in range(4):
                z=spectrum(exe,10,S[:n+1],I[:n])
                expected,raw=literal(10,S[:n+1],I[:n])
                self.assertEqual(z["counts"],expected)
                self.assertEqual(raw,tuple(b+max(0,n-3)*a for a,b in expected))
            # Positive literal control: x+a=b+c; free d extends it to a raw
            # 3v3 hit but cannot create a disjoint 3v3 trade with only four old IDs.
            T=((0,1,2,3),(0,1,4,5),(2,3,6,7),(8,9,10,11),(4,5,6,7))
            j=P.index((1,1,1,1))
            known=(j,)*4
            q=spectrum(exe,12,T,known)
            counts,hits=literal(12,T,known)
            self.assertEqual(q["counts"],counts)
            self.assertEqual(counts[j],(1,0))
            self.assertEqual(hits[j],1)
            self.assertIn(j,q["forbidden"])
            stop=spectrum(exe,10,S,I,budget=0)
            self.assertEqual(stop,dict(status="UNKNOWN",counts=None,forbidden=None,allowed=None))
            with self.assertRaises(ValueError):
                spectrum(exe,10,S[:-1]+(S[0],),I)

    def test_w38_frozen_progressive_diagnostics(self):
        # The #882 exact hosted verifier separately certifies this frozen prefix.
        # Full counts at W38 are diagnostic, not independently enumerated here.
        g,I=frozen()
        with TemporaryDirectory() as work:
            exe=compile_native(work);batch=compile_batch(work)
            for n in (425,768):
                dim,S=rows(g,n+1)
                z=spectrum(exe,dim,S,I[:n])
                self.assertEqual(z["status"],"COMPLETE")
                self.assertEqual(z["forbidden"],native_batch(batch,dim,S,I[:n])["forbidden"])
                self.assertEqual(len(z["counts"]),51)
                if n<len(I):
                    self.assertIn(I[n],z["allowed"])
                print("SPECTRUM W38",n,"forbidden",len(z["forbidden"]),
                      "M2",z["total2"],"M3",z["total3"],"counts",z["counts"],flush=True)


if __name__=="__main__":
    unittest.main()
