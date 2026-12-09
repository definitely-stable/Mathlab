"""Literal dense controls, exhaustive saturated matching cover and bounded replay."""
from itertools import combinations, product
from copy import deepcopy
from math import comb
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import random
import unittest

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector, assignment_text
from frontier_c3_structural_delta import geo, digest, counts, compile_native, replay, compare
from frontier_c3_structural_delta_hosted import hosted1344

P=palette()
RECT=((0,1,4,5),(0,1,6,7),(2,3,4,5),(2,3,6,7))
HH=((0,1,6,7),(2,3,8,9),(0,1,6,10),(2,4,7,8),(3,5,9,11),(4,5,10,11))
FORCED=((3,5,6,10),(0,5,9,10),(3,5,8,11),(1,5,6,11),(2,3,6,9),
        (0,3,10,11),(4,5,6,8),(1,2,9,11),(2,5,10,11),(1,5,6,8),
        (1,4,7,11),(0,3,6,8),(3,5,6,8),(2,4,9,10))
F_I=(13,19,33,46,35,31,2,13,4,43,9,4,33,24)


def dense(S,I,d):
    X=[_vector(d,s,P[j]) for s,j in zip(S,I)]
    for k in (1,2,3):
        seen={}
        for ids in combinations(range(len(S)),k):
            key=tuple(sum(X[i][c] for i in ids)%5 for c in range(d))
            if key in seen: return dict(order=k,left=seen[key],right=ids)
            seen[key]=ids
    return None


def anchor(S,I,m,d):
    """Literal dense qualification for SMALL test instances only."""
    z=dense(S[:m],I[:m],d)
    return dict(status="VERIFIED" if z is None else "COLLISION",checked=counts(m),
                identity=dict(n=m,dim=d,source_sha256=digest(geo(S[:m],d)),
                              assignment_sha256=digest(assignment_text(I[:m]))))


class FrontierC3StructuralDelta(unittest.TestCase):
    def test_saturated_star_exhaustive(self):
        edges=tuple(combinations(range(6),2))
        matchings=[set(p) for p in combinations(edges,3)
                   if len(set(sum(p,())))==6]
        stars=[{e for e in edges if v in e} for v in range(6)]
        self.assertEqual(len(matchings),15)
        self.assertTrue(all(len(s)==5 and all(len(s&m)==1 for m in matchings) for s in stars))
        for weights in product((0,1),repeat=15):
            c=[sum(w for e,w in zip(edges,weights) if e in star) for star in stars]
            self.assertEqual(sum(c),2*sum(weights))
            self.assertLessEqual(3*min(c),sum(weights))

    def test_forced_improvement_and_exact_limits(self):
        S,I=FORCED,F_I;d=12;m=len(I)-1;g=geo(S,d);a=anchor(S,I,m,d)
        self.assertIsNone(dense(S,I,d))
        self.assertEqual(a["status"],"VERIFIED")
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            p=replay(exe,g,I,m,6,anchor=a,mode="parent")
            q=replay(exe,g,I,m,6,anchor=a)
            z=compare(p,q)
            self.assertEqual(z["checked"],counts(len(I)))
            self.assertGreater(q["ledger"]["star_selected"],0)
            self.assertGreater(z["visit_reduction"],0)
            for caps,reason in ((dict(budget=0),"WORK_CAP"),
                                (dict(pair_cap=0),"PAIR_CAP"),
                                (dict(selection_cap=q["ledger"]["star_probes"]-1),"WORK_CAP"),
                                (dict(budget=q["ledger"]["work"]-1),"WORK_CAP")):
                bad=replay(exe,g,I,m,6,anchor=a,**caps)
                self.assertEqual((bad["status"],bad["reason"],bad["checked"]),("UNKNOWN",reason,None))
            same=replay(exe,g,I,m,6,anchor=a,budget=q["ledger"]["work"],
                        selection_cap=q["ledger"]["star_probes"])
            self.assertEqual(same["ledger"],q["ledger"])
            bad=deepcopy(q);bad["steps"][0]["parent_visits"]+=1
            with self.assertRaises(ArithmeticError): compare(p,bad)

    def test_collision_controls_and_random_dense(self):
        rng=random.Random(631)
        pool=[a+b for a in combinations(range(6),2) for b in combinations(range(6,12),2)]
        fixtures=[(RECT,(0,)*4,3,8,4,2),(HH,(0,)*6,5,12,6,3),
                  (RECT,(0,)*4,2,8,4,2),
                  (FORCED,F_I,1,12,6,None),(FORCED,F_I,14,12,6,None)]
        for _ in range(12):
            S=tuple(rng.sample(pool,12));I=tuple(rng.randrange(51) for _ in S)
            z=dense(S,I,12)
            fixtures.append((S,I,3,12,6,None if z is None else z["order"]))
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for S,I,m,d,split,order in fixtures:
                a=anchor(S,I,m,d);self.assertEqual(a["status"],"VERIFIED")
                results=[replay(exe,geo(S,d),I,m,split,anchor=a,mode=mode)
                         for mode in ("parent","star")]
                expected="COMPLETE" if order is None else "COLLISION"
                for q in results:
                    self.assertEqual(q["status"],expected)
                    if order is None: self.assertEqual(q["checked"],counts(len(S)))
                    else:
                        self.assertIsNone(q["checked"])
                        self.assertIn(q["witness"]["order"],(2,3))
                        self.assertIsNotNone(dense(S[:q["processed"]+1],I[:q["processed"]+1],d))
                if order is None: compare(*results)
                if S in (RECT,HH):
                    self.assertTrue(all(q["witness"]["order"]==order for q in results))
            # Deliberately invalid old-only anchor cannot qualify even when m=n.
            a=anchor(RECT,(0,)*4,4,8)
            self.assertEqual(a["status"],"COLLISION")
            with self.assertRaises(ArithmeticError): replay(exe,geo(RECT,8),(0,)*4,4,4,anchor=a)

    def test_anchor_and_parser_fail_closed(self):
        S,I=FORCED,F_I;d=12;m=13;g=geo(S,d);a=anchor(S,I,m,d)
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for key in ("source_sha256","assignment_sha256"):
                bad=deepcopy(a);bad["identity"][key]="0"*64
                with self.assertRaises(ArithmeticError): replay(exe,g,I,m,6,anchor=bad)
            with self.assertRaises(ValueError): replay(exe,g,I,m,5,anchor=a)
            with self.assertRaises(ValueError): replay(exe,g,I,m,6,anchor=a,selection_cap=-1)
            for raw in ("STATUS COMPLETE NONE 14 "+"0 "*11+"\n",
                        "STATUS UNKNOWN WORK_CAP 13 "+"0 "*11+"\n",
                        "STATUS COLLISION DUPLICATE 13 "+"0 "*11+"\nWITNESS 2 0 13 1 2\n"):
                with patch("frontier_c3_structural_delta.subprocess.run",
                           return_value=SimpleNamespace(stdout=raw)):
                    with self.assertRaises(ArithmeticError): replay(exe,g,I,m,6,anchor=a)

    def test_frozen_original_1344(self):
        g,A,I,_,c=hosted1344()
        self.assertEqual((len(g["flags"]),len(A),len(I)),(5265,1280,1344))
        self.assertEqual(I[:1280],A)
        self.assertEqual(counts(len(I)),tuple(c["sum_counts"]))
        self.assertEqual(comb(1344,3)-comb(1280,3),55009984)
        self.assertEqual(comb(1344,2)-comb(1280,2),83936)


if __name__=="__main__":
    unittest.main()
