"""Exact spectral certificate, marginal counterexamples, genuine GQ receipts."""
from itertools import product, combinations
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import random
import unittest

from gio_generalized_gq import model
from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import certificate as incremental
from frontier_c3_compressed_index import geometry_text
from frontier_c3_w38_progressive import frozen
from frontier_c3_quotient_lattice import compile_native as compile_reference, census as reference
from frontier_c3_quotient_energy import spectral_certificate, fibre_bounds, compile_native, census

ROOT=Path(__file__).resolve().parents[1]
P=palette()


def direct(A,B):
    """Independent literal edge enumeration; moments via match count, not histograms."""
    m=[0]*4;single=[0]*4
    for a in A:
        for b in B:
            k=0
            for i in range(4):
                if a[i]==b[i]:
                    k+=1;single[i]+=1
            if k==4:
                raise AssertionError("different checksum slices")
            m[k]+=1
    z=fibre_bounds(len(A),len(B),sum(k*m[k] for k in range(4)),
                   sum(comb(k,2)*m[k] for k in range(4)),
                   m[3],max(single))
    assert z["exact"]==m[0]
    return z


def rows(g,n):
    x=geometry_text(g,range(n)).splitlines()
    return int(x[0].split()[1]),tuple(tuple(map(int,l.split())) for l in x[1:])


class FrontierC3QuotientEnergy(unittest.TestCase):
    def test_exact_spectrum_and_graph(self):
        h=spectral_certificate()
        self.assertEqual(sum(h.values()),125)
        self.assertEqual(h[327,13],8)
        # Exact trace of GG^T, independently from degree 51.
        self.assertEqual(sum(a*m for (a,b),m in h.items()),2*125*51)
        self.assertEqual(sum(b*m for (a,b),m in h.items()),0)
        A=[x for x in product(range(5),repeat=4) if sum(x)%5==0]
        B=[x for x in product(range(5),repeat=4) if sum(x)%5==4]
        self.assertEqual(len(A),125);self.assertEqual(len(B),125)
        self.assertEqual(direct(A,B)["exact"],6375)
        # Mean density is not a deterministic upper/lower bound.
        x=(0,0,0,0)
        self.assertEqual(direct([x],[(1,1,1,1)])["exact"],1)
        self.assertEqual(direct([x],[(4,0,0,0)])["exact"],0)
        rng=random.Random(741)
        for a,b in [(1,125),(125,1),(10,100),(50,75),(62,62),(100,100),(124,124)]:
            for _ in range(4):
                direct(rng.sample(A,a),rng.sample(B,b))
        # A nontrivial deterministic improvement over degree-only upper.
        z=direct(A[:62],B[:62])
        self.assertLess(z["spectral_upper"],z["degree_upper"])

    def test_native_marginals_and_fail_closed(self):
        U=((0,1,2,3),(0,1,4,5),(2,3,6,7),(8,9,10,11),(4,5,6,7))
        T=((0,1,2,3),(0,1,4,5),(2,3,4,5),(8,9,10,11),(4,5,6,7))
        j=P.index((1,1,1,1))
        with TemporaryDirectory() as work:
            exe=compile_native(work);ref=compile_reference(work)
            for S,expected in [(U,1),(T,0)]:
                q=census(exe,12,S,(j,)*4)
                z=reference(ref,12,S,(j,)*4)
                self.assertEqual(q["exact_mass"],expected)
                self.assertEqual(q["exact_mass"],z["exact_mass"])
                self.assertEqual(q["orders"][2]["raw"],z["raw_projection"][0][15])
                self.assertEqual(q["orders"][3]["raw"],z["raw_projection"][1][15])
            self.assertEqual(census(exe,12,U,(j,)*4,subset_cap=0)["status"],"UNKNOWN")
            self.assertEqual(census(exe,12,U,(j,)*4,matched_cap=0)["status"],"UNKNOWN")
            self.assertEqual(census(exe,12,U[-1:],(),subset_cap=0,matched_cap=0)["exact_mass"],0)
            with self.assertRaises(ValueError):
                census(exe,12,U[:-1]+(U[0],),(j,)*4)

    def test_genuine_fibre_energy(self):
        w32=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())
        w33=next(x for x in incremental()["fixtures"] if x["kind"]=="W33")
        g,I=frozen()
        cases=[(model("W32","correlated"),44,w32["palette_indices"],3,213,39),
               (model("W33","correlated"),79,w33["palette_indices"],0,3,2),
               (model("W33","correlated"),159,w33["palette_indices"],1,278,37),
               (g,425,I,0,5,0),(g,768,I,0,3,0)]
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for g,n,I,Q2,Q3,E in cases:
                dim,S=rows(g,n+1)
                q=census(exe,dim,S,I[:n])
                self.assertEqual(q["status"],"COMPLETE")
                self.assertEqual(q["subsets"],(n,comb(n,2),comb(n,3)))
                self.assertEqual(q["orders"][2].get("raw",0),Q2)
                self.assertEqual(q["orders"][3].get("raw",0),Q3)
                self.assertEqual(q["exact_mass"],E)
                print("ENERGY",g["kind"],n,json.dumps(dict(
                    subsets=q["subsets"],matched_rows=q["matched_rows"],
                    orders=q["orders"],correction=q["correction"],mass=q["exact_mass"],
                    upper=q["upper"],guaranteed=q["guaranteed_allowed"])),flush=True)


if __name__=="__main__":
    unittest.main()
