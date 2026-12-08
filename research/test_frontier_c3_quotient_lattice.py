"""Independent quotient projection and exact W38 spectrum comparison."""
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
from frontier_c3_forbidden_spectrum import compile_native as compile_spectrum, spectrum
from frontier_c3_quotient_lattice import compile_native, census, lattice, RESIDUES

P=palette()
ROOT=Path(__file__).resolve().parents[1]


def rows(g,n):
    z=geometry_text(g,range(n)).splitlines()
    return int(z[0].split()[1]),tuple(tuple(map(int,x.split())) for x in z[1:])


def literal(dim,S,I):
    """Independent dense GF5 quotient oracle, all old (k-1)/k named subset pairs."""
    n=len(I);V=[]
    for s,j in zip(S,I):
        x=[0]*dim
        for c,b in zip(s,P[j]):
            x[c]=b
        V.append(x)
    slot=set(S[-1]);outside=tuple(c for c in range(dim) if c not in slot)
    subsets={}
    for k in (1,2,3):
        subsets[k]=[(ids,tuple(sum(V[i][c] for i in ids)%5 for c in range(dim)))
                    for ids in combinations(range(n),k)]
    result={z:[0,0,0] for z in RESIDUES}
    for k in (2,3):
        for A,a in subsets[k-1]:
            for B,b in subsets[k]:
                if any(a[c]!=b[c] for c in outside):
                    continue
                z=tuple((b[c]-a[c])%5 for c in S[-1])
                result[z][k-2]+=1
                common=len(set(A).intersection(B))
                if common:
                    assert k==3 and common==1
                    result[z][2]+=1
    return {z:tuple(v) for z,v in result.items()}


class FrontierC3QuotientLattice(unittest.TestCase):
    def test_partial_full_support_and_raw_overlap(self):
        # Partial residue (2,2,0,0) exists, yet all 51 weight-four values
        # are free. The fourth old owner gives a raw overlap extension.
        T=((0,1,2,3),(0,1,4,5),(2,3,4,5),(8,9,10,11),(4,5,6,7))
        j=P.index((1,1,1,1))
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            q=census(exe,12,T,(j,)*4)
            self.assertEqual(q["raw"],literal(12,T,(j,)*4))
            self.assertEqual(q["raw"][(2,2,0,0)],(1,1,1))
            self.assertEqual(q["exact_mass"],0)
            self.assertEqual(q["allowed"],tuple(range(51)))
            self.assertGreater(q["disjoint_projection"][0][15],0)
            self.assertIn(2,q["zero_slots"][0])
            self.assertIn(3,q["zero_slots"][0])
            # Full-support positive control, same one-common-owner identity.
            U=((0,1,2,3),(0,1,4,5),(2,3,6,7),(8,9,10,11),(4,5,6,7))
            v=census(exe,12,U,(j,)*4)
            self.assertEqual(v["raw"],literal(12,U,(j,)*4))
            self.assertEqual(v["raw"][(1,1,1,1)],(1,1,1))
            self.assertEqual(v["counts"][j],(1,0))
            self.assertEqual(census(exe,12,U,(j,)*4,subset_cap=0)["status"],"UNKNOWN")
            self.assertEqual(census(exe,12,U,(j,)*4,join_cap=0)["status"],"UNKNOWN")
            self.assertEqual(census(exe,12,U[-1:],(),subset_cap=0,join_cap=0)["allowed"],
                             tuple(range(51)))
            with self.assertRaises(ValueError):
                census(exe,12,U[:-1]+(U[0],),(j,)*4)
            with self.assertRaises(ValueError):
                lattice({},4)

    def test_small_genuine_quotient_all_125(self):
        w32=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())
        I=w32["palette_indices"]
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for n in (0,3,12,18):
                dim,S=rows(model("W32","correlated"),n+1)
                q=census(exe,dim,S,I[:n])
                self.assertEqual(q["raw"],literal(dim,S,I[:n]))
                self.assertEqual(q["subsets"],(n,comb(n,2),comb(n,3)))
                self.assertIn(I[n],q["allowed"])

    def test_full_w32_w33_and_w38_independent_spectra(self):
        w32=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())
        w33=next(x for x in incremental()["fixtures"] if x["kind"]=="W33")
        g,I=frozen()
        cases=[(model("W32","correlated"),44,w32["palette_indices"]),
               (model("W33","correlated"),79,w33["palette_indices"]),
               (model("W33","correlated"),159,w33["palette_indices"]),
               (g,425,I),(g,768,I)]
        with TemporaryDirectory() as work:
            exe=compile_native(work);other=compile_spectrum(work)
            for g,n,I in cases:
                dim,S=rows(g,n+1)
                q=census(exe,dim,S,I[:n])
                z=spectrum(other,dim,S,I[:n])
                self.assertEqual(q["status"],"COMPLETE")
                self.assertEqual(q["counts"],z["counts"])
                self.assertEqual(q["forbidden"],z["forbidden"])
                self.assertEqual(q["subsets"],(n,comb(n,2),comb(n,3)))
                self.assertLessEqual(q["guaranteed_allowed"],len(q["allowed"]))
                # Independently reconstructed PG(3,q), exact full radix-five
                # pair/triple dictionaries, querying all 125 residues. No
                # projected joins or native implementation shared.
                receipts={
                    ("W32",44):(
                        (0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,3),
                        (0,1,1,4,0,6,2,18,2,3,5,20,5,19,58,213),
                        (0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,2),
                        (0,1,1,2,0,5,1,8,2,0,2,12,3,8,8,37)),
                    ("W33",79):(
                        (0,)*16,
                        (0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,3),
                        (0,)*16,
                        (0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,2)),
                    ("W33",159):(
                        (0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,1),
                        (0,3,1,7,0,8,6,32,3,10,8,31,5,192,23,278),
                        (0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0),
                        (0,3,1,3,0,5,5,15,3,4,4,13,2,19,8,37))}
                receipt=receipts.get((g["kind"],n))
                if receipt is not None:
                    self.assertEqual(q["raw_projection"]+q["exact_support"],receipt)
                if n<len(I):self.assertIn(I[n],q["allowed"])
                print("QUOTIENT",g["kind"],n,json.dumps(dict(
                    subsets=q["subsets"],joins=q["joins"],
                    forbidden=len(q["forbidden"]),mass=q["exact_mass"],
                    raw_projection=q["raw_projection"],
                    disjoint_projection=q["disjoint_projection"],
                    exact_support=q["exact_support"],
                    zero_slots=q["zero_slots"])),flush=True)


if __name__=="__main__":
    unittest.main()
