"""Conditional delta oracle: exact dense witness controls and full-verifier comparison."""
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
import json
from itertools import combinations

from frontier_c3_w38_delta import delta, compile_delta, frozen832, counts
from frontier_c3_w38_verifier import native as full, compile_native as compile_full, signature_census
from frontier_c3_compressed_index import geometry_text
from gio_generalized_gq import model
from frontier_c3_incremental import _vector
from frontier_c3_conflict_palette import palette

ROOT=Path(__file__).resolve().parents[1]/"docs/research/catalog"


def dense(geo,I,m):
    n,d=map(int,geo.splitlines()[0].split())
    S=[tuple(map(int,s.split())) for s in geo.splitlines()[1:]]
    X=[_vector(d,s,palette()[i]) for s,i in zip(S,I)]
    for k in (1,2,3):
        old=set(); new=set()
        for ids in combinations(range(n),k):
            x=tuple(sum(X[i][c] for i in ids)%5 for c in range(d))
            if ids[-1]<m:
                old.add(x)
            else:
                if x in new:
                    return False
                new.add(x)
        if old&new:
            return False
    return True


class FrontierC3W38Delta(unittest.TestCase):
    def test_exact_frozen_hosted_receipt(self):
        g,A,I=frozen832()
        self.assertEqual((len(A),len(I)),(768,832))
        self.assertEqual(I[:768],A)
        self.assertEqual(counts(832),(832,345696,95642560))
        self.assertEqual(sum(counts(832))-sum(counts(768)),20490976)

    def test_real_w32_and_independent_census(self):
        g=model("W32","correlated")
        I=tuple(json.loads((ROOT/"frontier-2026-c3-magnitude-w32.json").read_text())["palette_indices"])
        geo=geometry_text(g,range(len(I)))
        S=tuple(tuple(map(int,s.split())) for s in geo.splitlines()[1:])
        with TemporaryDirectory() as work:
            exe=compile_delta(work);oracle=compile_full(work)
            self.assertEqual(full(oracle,geo,I,work,h=4)["status"],"VERIFIED")
            for m in (1,22,44,45):
                for h in (0,2,4):
                    self.assertTrue(dense(geo,I,m))
                    z=delta(exe,geo,I[:m],I,work,h=h)
                    self.assertEqual(z["status"],"DELTA_VERIFIED")
                    before=signature_census(S[:m],I[:m],h)
                    after=signature_census(S,I,h)
                    self.assertEqual(z["rows"],tuple(a+tuple(y-x for x,y in zip(a,b))
                                                     for a,b in zip(before,after)))
                    self.assertEqual(z["new"],tuple(y-x for x,y in zip(counts(m),counts(len(I)))))
                    self.assertEqual(tuple(x+y for x,y in zip(z["scanned"],z["skipped"])),counts(m))

    def test_cross_new_collision_and_conditional_scope(self):
        geo="4 12\n0 1 4 5\n2 3 6 7\n0 1 6 7\n2 3 4 5\n"
        with TemporaryDirectory() as work:
            exe=compile_delta(work);oracle=compile_full(work)
            for m in (1,2,3):
                for h in (0,4):
                    I=(0,)*4
                    self.assertFalse(dense(geo,I,m))
                    z=delta(exe,geo,I[:m],I,work,h=h)
                    self.assertEqual(z["status"],"COLLISION")
                    self.assertEqual(z["witness"]["order"],2)
                    self.assertEqual({frozenset(z["witness"][k]) for k in ("left","right")},
                                     {frozenset((0,1)),frozenset((2,3))})
            # Old-only collisions are intentionally not tested by a delta.
            # Adding a column can propagate an old pair collision to a new triple,
            # so use an unchanged old prefix for the essential counterexample.
            I=(0,)*4
            self.assertTrue(dense(geo,I,4))
            self.assertEqual(delta(exe,geo,I,I,work)["status"],"DELTA_VERIFIED")
            self.assertEqual(full(oracle,geo,I,work)["status"],"COLLISION")

    def test_genuine_d6_three_sum_collision(self):
        from gio_resilience import source_first_d6
        g=model("W32","correlated")
        ids=min(source_first_d6(g,set(range(len(g["flags"])))))
        geo=geometry_text(g,ids)
        I=(0,)*6
        with TemporaryDirectory() as work:
            exe=compile_delta(work);oracle=compile_full(work)
            self.assertEqual(full(oracle,geo,I,work)["witness"]["order"],3)
            for m in (1,5):
                self.assertFalse(dense(geo,I,m))
                z=delta(exe,geo,I[:m],I,work,h=4)
                self.assertEqual((z["status"],z["witness"]["order"]),("COLLISION",3))
                self.assertEqual(set(z["witness"]["left"]+z["witness"]["right"]),set(range(6)))

    def test_budget_and_identity_gates(self):
        geo="3 12\n0 1 2 3\n4 5 6 7\n8 9 10 11\n"
        I=(0,)*3
        with TemporaryDirectory() as work:
            exe=compile_delta(work)
            z=delta(exe,geo,I[:2],I,work,h=0)
            self.assertEqual((z["status"],z["delta_max"]),("DELTA_VERIFIED",2))
            self.assertEqual(z["new"],(1,2,1))
            for kw,reason in [({"bucket_cap":1},"BUCKET_CAP"),({"sum_cap":0},"SUM_CAP"),
                              ({"pair_cap":2},"PAIR_CAP"),({"plan_cap":2},"PLAN_CAP")]:
                self.assertEqual(delta(exe,geo,I[:2],I,work,h=0,**kw)["reason"],reason)
            with self.assertRaises(ValueError):
                delta(exe,geo,(1,0),I,work)
            with self.assertRaises(ValueError):
                delta(exe,geo,(),I,work)
            with self.assertRaises(ValueError):
                delta(exe,geo,I[:2],I,work,h=7)


if __name__=="__main__":
    unittest.main()
