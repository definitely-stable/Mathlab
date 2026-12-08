"""Independent dense oracle and exact original-owner repair controls."""
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import unittest
from unittest.mock import patch

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector
from frontier_c3_forbidden_spectrum import compile_native, spectrum
from frontier_c3_w38_verifier import compile_native as compile_full
from frontier_c3_single_repair import repair, qualified, hosted1024
from frontier_c3_compressed_index import geometry_text
from gio_generalized_gq import model

P=palette()
RECT=((0,1,4,5),(2,3,6,7),(0,1,6,7),(2,3,4,5))
ROOT=Path(__file__).resolve().parents[1]


def dense(dim,S,A):
    X=[_vector(dim,s,P[j]) for s,j in zip(S,A)]
    for k in (1,2,3):
        seen=set()
        for ids in combinations(range(len(A)),k):
            x=tuple(sum(X[i][c] for i in ids)%5 for c in range(dim))
            if x in seen:
                return False
            seen.add(x)
    return True


def exhaustive(dim,S,I,T,M):
    """No witness pruning; enumerate all radius-one assignments independently."""
    if not dense(dim,S[:-1],I):
        raise ValueError("invalid input for dense oracle")
    for p in T:
        if dense(dim,S,I+(p,)):
            return True
        for v in M:
            for c in range(51):
                if c!=I[v] and dense(dim,S,I[:v]+(c,)+I[v+1:]+(p,)):
                    return True
    return False


class FrontierC3SingleRepair(unittest.TestCase):
    def test_exact_hosted_receipt(self):
        g,I=hosted1024()
        self.assertEqual((len(g['flags']),len(I)),(5265,1024))

    def test_radius_one_matches_exhaustive_rectangle(self):
        I=(0,)*3
        with TemporaryDirectory() as work:
            exe=compile_native(work); oracle=compile_full(work)
            q=spectrum(exe,8,RECT,I)
            self.assertEqual(q["status"],"COMPLETE")
            self.assertIn(0,q["forbidden"])
            for T in ((0,), (0,1), (50,)):
                for M in ((),(0,),(1,),(2,),tuple(range(3))):
                    z=repair(exe,8,RECT,I,T,M,max_calls=64)
                    expected=exhaustive(8,RECT,I,T,M)
                    self.assertEqual(z["status"],"CONDITIONAL_FOUND" if expected else "NO_REPAIR")
                    if expected:
                        A=z["indices"]
                        self.assertTrue(dense(8,RECT,A))
                        C=tuple(i for i in range(3) if A[i]!=I[i])
                        self.assertEqual(C,z["changed"])
                        self.assertLessEqual(len(C),1)
                        self.assertTrue(set(C)<=set(M))
                        self.assertIn(A[-1],T)
            geo="4 8\n"+"\n".join(" ".join(map(str,s)) for s in RECT)+"\n"
            z=qualified(exe,oracle,geo,I,work,patterns=(0,))
            self.assertEqual(z["status"],"VERIFIED_REPAIR")
            self.assertEqual(len(z["changed"]),1)
            self.assertEqual(z["checked"],(4,6,4))

    def test_frozen_w32_forced_forbidden_and_pruning(self):
        g=model("W32","correlated")
        geo=geometry_text(g,range(45))
        dim=int(geo.splitlines()[0].split()[1])
        S=tuple(tuple(map(int,s.split())) for s in geo.splitlines()[1:])
        I=tuple(json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())["palette_indices"])[:44]
        with TemporaryDirectory() as work:
            exe=compile_native(work);oracle=compile_full(work)
            q=spectrum(exe,dim,S,I)
            self.assertEqual(len(q["forbidden"]),29)
            p=min(q["forbidden"],key=lambda j:(sum(q["counts"][j]),j))
            self.assertFalse(dense(dim,S,I+(p,)))
            z=qualified(exe,oracle,geo,I,work,patterns=(p,),max_calls=32)
            self.assertEqual(z["status"],"VERIFIED_REPAIR")
            self.assertEqual(len(z["changed"]),1)
            self.assertEqual(z["indices"][-1],p)
            self.assertTrue(dense(dim,S,z["indices"]))
            self.assertLessEqual(z["plan"]["candidate_pairs"],5)
            self.assertGreaterEqual(z["plan"]["pruned_pairs"],39)
            # If no owner in a literal witness is mutable, the requested
            # pattern cannot be repaired, even with arbitrarily many changes
            # restricted to the complement of that witness.
            l,r=q["witnesses"][p]; locked=(set(l)|set(r))-{44}
            M=tuple(i for i in range(44) if i not in locked)
            nope=repair(exe,dim,S,I,patterns=(p,),mutable=M)
            self.assertEqual((nope["status"],nope["calls"]),("NO_REPAIR",1))

    def test_genuine_d6_and_independent_oracle(self):
        from gio_resilience import source_first_d6
        g=model("W32","correlated")
        ids=min(source_first_d6(g,set(range(len(g["flags"])))))
        geo=geometry_text(g,ids)
        d=int(geo.splitlines()[0].split()[1])
        S=tuple(tuple(map(int,s.split())) for s in geo.splitlines()[1:])
        I=(0,)*5
        with TemporaryDirectory() as work:
            exe=compile_native(work); oracle=compile_full(work)
            self.assertTrue(dense(d,S[:-1],I))
            self.assertFalse(dense(d,S,I+(0,)))
            q=spectrum(exe,d,S,I)
            self.assertEqual(q["counts"][0],(0,1))
            for M in ((),(0,),(4,),tuple(range(5))):
                z=qualified(exe,oracle,geo,I,work,patterns=(0,),mutable=M,max_calls=64)
                expected=exhaustive(d,S,I,(0,),M)
                self.assertEqual(z["status"],"VERIFIED_REPAIR" if expected else "NO_REPAIR")
                if expected:
                    self.assertTrue(dense(d,S,z["indices"]))

    def test_unknown_timeout_and_invalid_prefix(self):
        I=(0,)*3
        with TemporaryDirectory() as work:
            exe=compile_native(work);oracle=compile_full(work)
            self.assertEqual(repair(exe,8,RECT,I,max_calls=0)["reason"],"CALL_CAP")
            z=repair(exe,8,RECT,I,patterns=(0,),max_calls=1)
            self.assertEqual((z["status"],z["reason"],z["indices"]),("UNKNOWN","CALL_CAP",None))
            z=repair(exe,8,RECT,I,budget=0)
            self.assertEqual((z["status"],z["indices"]),("UNKNOWN",None))
            with patch("frontier_c3_single_repair.spectrum",side_effect=subprocess.TimeoutExpired("spectrum",1)):
                z=repair(exe,8,RECT,I)
                self.assertEqual((z["status"],z["reason"],z["indices"]),("UNKNOWN","TIMEOUT",None))
            with self.assertRaises(ValueError):
                repair(exe,8,RECT,I,mutable=(3,))
            with self.assertRaises(ValueError):
                repair(exe,8,RECT,I,patterns=(0,0))
            extra=RECT+((8,9,10,11),)
            geo="5 12\n"+"\n".join(" ".join(map(str,s)) for s in extra)+"\n"
            with self.assertRaises(ArithmeticError):
                qualified(exe,oracle,geo,(0,)*4,work)


if __name__=="__main__":
    unittest.main()
