"""Complete native finite witness acceptance and small independent prefix checks."""
from itertools import combinations
from math import comb
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from gio_generalized_gq import model
from frontier_c3_conflict_palette import palette
from frontier_c3_csp import trade_census, actual_supports
from gio_resilience import source_first_d6
from frontier_c3_incremental import (Prefix,geometry_text,assignment_text,compile_native,
    native_search,native_verify,certificate,check_frozen)


def dense_unique(S,P,dim):
    cols=[]
    for s,p in zip(S,P):
        v=[0]*dim
        for c,a in zip(s,p):
            v[c]=a
        cols.append(v)
    seen=set()
    for k in range(4):
        for I in combinations(range(len(cols)),k):
            v=tuple(sum(cols[i][c] for i in I)%5 for c in range(dim))
            if v in seen:
                return False
            seen.add(v)
    return True


class FrontierC3Incremental(unittest.TestCase):
    def test_prefix_iff_all_palette_choices(self):
        g=model("W32","correlated")
        dim=g["aP"]+g["aL"]
        D=actual_supports(g,range(12))
        S=[tuple(c if a==0 else g["aP"]+c for a,c in s) for s in D]
        P=palette()
        x=Prefix(dim)
        chosen_s=[]
        chosen_p=[]
        chosen_ids=[]
        for i,s in enumerate(S):
            accepted=[]
            for p in P:
                z=x.candidate(i,s,p)
                expected=dense_unique(chosen_s+[s],chosen_p+[p],dim)
                self.assertEqual(z["accepted"],expected)
                if expected:
                    accepted.append(p)
                else:
                    # Independent witness sum and original IDs.
                    V={j:(a,b) for j,a,b in zip(chosen_ids+[i],chosen_s+[s],chosen_p+[p])}
                    def literal(ids):
                        out=[0]*dim
                        for j in ids:
                            a,b=V[j]
                            for c,v in zip(a,b):
                                out[c]=(out[c]+v)%5
                        return tuple(out)
                    self.assertIn(i,z["new"])
                    self.assertNotIn(i,z["old"])
                    self.assertEqual(literal(z["new"]),literal(z["old"]))
            if accepted:
                p=accepted[0]
                self.assertTrue(x.append(i,s,p)["accepted"])
                chosen_s.append(s);chosen_p.append(p);chosen_ids.append(i)
            for k in (1,2,3):
                self.assertEqual(len(x.index[k]),comb(len(chosen_s),k))
        self.assertTrue(dense_unique(chosen_s,chosen_p,dim))

    def test_native_frozen_full_w33_w34_and_replay(self):
        c=certificate()
        self.assertEqual({f["kind"] for f in c["fixtures"]},{"W33","W34"})
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for f in c["fixtures"]:
                g=model(f["kind"],"correlated")
                n=len(g["flags"])
                self.assertEqual(n,160 if f["kind"]=="W33" else 425)
                counts=check_frozen(g,f,exe["verify"],work)
                self.assertEqual(counts,tuple(comb(n,k) for k in range(4)))
                # Re-run the construction. Correctness is required; exact
                # shuffle order across standard-library versions is not.
                geometry=geometry_text(g)
                replay=native_search(exe["search"],geometry)
                self.assertEqual(replay["accepted"],n)
                self.assertEqual(native_verify(exe["verify"],geometry,replay["indices"],work),counts)
                # Independent inherited sparse checker for bounded subset.
                ids=tuple(range(16))
                S=actual_supports(g,ids)
                P=tuple(palette()[f["palette_indices"][i]] for i in ids)
                z=trade_census(S,P)
                self.assertEqual(z["status"],"COMPLETE")
                self.assertEqual(z["counts"],{2:0,3:0})

    def test_negative_native_verification(self):
        g=model("W32","correlated")
        A=set(range(len(g["flags"])))
        D=source_first_d6(g,A)
        self.assertTrue(D)
        ids=min(D)
        geometry=geometry_text(g,ids)
        S=actual_supports(g,ids)
        self.assertGreater(trade_census(S,((1,1,1,1),)*6)["counts"][3],0)
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            with self.assertRaises(subprocess.CalledProcessError):
                native_verify(exe["verify"],geometry,(0,)*6,work)
            replay=native_search(exe["search"],geometry)
            self.assertEqual(replay["accepted"],6)
            self.assertEqual(native_verify(exe["verify"],geometry,replay["indices"],work),(1,6,15,20))
        with self.assertRaises(ValueError):
            assignment_text([-1])
        with self.assertRaises(ValueError):
            geometry_text(g,[0,0])


if __name__=="__main__":
    unittest.main()
