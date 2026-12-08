"""Independent dense exhaustive deletion oracle; no spectrum/witness pruning."""
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import unittest
from unittest.mock import patch

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector
from frontier_c3_forbidden_spectrum import compile_native
from frontier_c3_w38_verifier import compile_native as compile_full
from frontier_c3_compressed_index import geometry_text
from frontier_c3_transversal import DOUBLE_D6, transversals, qualified
from gio_generalized_gq import model

P=palette()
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


def brute(dim,S,I,p,M,r):
    assert dense(dim,S[:-1],I)
    out=[]
    for k in range(min(r,len(M))+1):
        for D in combinations(sorted(M),k):
            R=[i for i in range(len(I)) if i not in D]
            A=tuple(I[i] for i in R)+(p,)
            Q=tuple(S[i] for i in R)+(S[-1],)
            if dense(dim,Q,A) and not any(set(F)<=set(D) for F in out):
                out.append(D)
    return tuple(out)


class FrontierC3Transversal(unittest.TestCase):
    def test_double_d6_all_minimal_transversals(self):
        S=DOUBLE_D6; I=(0,)*10
        self.assertTrue(dense(20,S[:-1],I))
        self.assertFalse(dense(20,S,I+(0,)))
        with TemporaryDirectory() as work:
            exe=compile_native(work);oracle=compile_full(work)
            for radius in (0,1,2,3):
                z=transversals(exe,20,S,I,0,radius=radius,max_calls=512)
                self.assertEqual(z["status"],"COMPLETE")
                expected=brute(20,S,I,0,tuple(range(10)),radius)
                self.assertEqual(z["minimal_sets"],expected)
                self.assertEqual(z["minimum"],len(expected[0]) if expected else None)
                self.assertLessEqual(z["calls"],sum(5**k for k in range(radius+1)))
                if radius>=2:
                    self.assertEqual(z["minimal_sets"],tuple((i,j) for i in range(5) for j in range(5,10)))
                    self.assertEqual((z["minimum"],z["lower_bound"],len(z["packing"])),(2,2,2))
            geo="11 20\n"+"\n".join(" ".join(map(str,s)) for s in S)+"\n"
            q=qualified(exe,oracle,geo,I,0,work,radius=2)
            self.assertEqual(len(q["deletion_checks"]),25)
            self.assertTrue(all(x["checked"]==(9,36,84) for x in q["deletion_checks"]))

    def test_protected_and_allowed_patterns(self):
        S=DOUBLE_D6;I=(0,)*10
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for M in ((),(0,),tuple(range(5)),(0,5),(0,1,5,6)):
                z=transversals(exe,20,S,I,0,mutable=M,radius=2)
                self.assertEqual(z["status"],"COMPLETE")
                self.assertEqual(z["minimal_sets"],brute(20,S,I,0,M,2))
                self.assertEqual(z["locked_witness"],not (set(M)&set(range(5)) and set(M)&set(range(5,10))))
            p=next(j for j in range(1,51) if dense(20,S,I+(j,)))
            z=transversals(exe,20,S,I,p,mutable=(),radius=0)
            self.assertEqual((z["minimum"],z["minimal_sets"],z["calls"]),(0,((),),1))

    def test_unknown_preserves_scope(self):
        I=(0,)*10
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            z=transversals(exe,20,DOUBLE_D6,I,0,max_calls=0)
            self.assertEqual((z["status"],z["reason"],z["minimum"],z["minimal_sets"]),
                             ("UNKNOWN","CALL_CAP",None,None))
            z=transversals(exe,20,DOUBLE_D6,I,0,radius=2,max_calls=4)
            self.assertEqual((z["status"],z["minimal_sets"],z["minimum"]),("UNKNOWN",None,None))
            self.assertTrue(all(dense(20,tuple(s for i,s in enumerate(DOUBLE_D6) if i not in D),
                                      (0,)*(11-len(D))) for D in z["feasible_deletions"]))
            z=transversals(exe,20,DOUBLE_D6,I,0,budget=0)
            self.assertEqual((z["status"],z["reason"]),("UNKNOWN","ORACLE_BUDGET"))
            with patch("frontier_c3_transversal.spectrum",side_effect=subprocess.TimeoutExpired("spectrum",1)):
                z=transversals(exe,20,DOUBLE_D6,I,0)
                self.assertEqual((z["status"],z["reason"]),("UNKNOWN","TIMEOUT"))
            with self.assertRaises(ValueError):
                transversals(exe,20,DOUBLE_D6,I,0,mutable=(10,))
            with self.assertRaises(ValueError):
                transversals(exe,20,DOUBLE_D6,I,True)

    def test_genuine_w32_transversal_and_original_ids(self):
        g=model("W32","correlated")
        geo=geometry_text(g,range(45))
        d=int(geo.splitlines()[0].split()[1])
        S=tuple(tuple(map(int,s.split())) for s in geo.splitlines()[1:])
        I=tuple(json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())["palette_indices"])[:44]
        # Prior #888 forced p=1, repaired original ID 9; verify all singleton
        # deletions via dense independent enumeration, not only that candidate.
        with TemporaryDirectory() as work:
            exe=compile_native(work);oracle=compile_full(work)
            z=qualified(exe,oracle,geo,I,1,work,radius=1,max_calls=6)
            self.assertEqual(z["status"],"COMPLETE")
            self.assertEqual(z["minimal_sets"],brute(d,S,I,1,tuple(range(44)),1))
            self.assertEqual(z["minimum"],1)
            self.assertIn((9,),z["minimal_sets"])
            self.assertLessEqual(z["calls"],6)


if __name__=="__main__":
    unittest.main()
