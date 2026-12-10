"""Independent literal histogram, old-only collision, and fail-closed tests."""
from itertools import combinations
from tempfile import TemporaryDirectory
import unittest

from frontier_c3_guarded_recoloring import (guarded, conditional_rows, anchor_pattern,
    score,P)
from frontier_c3_conditional_flow import literal_final
from frontier_c3_exceptional_mass import signs
from frontier_c3_w38_verifier import compile_native as compile_verify
from frontier_c3_multi_pivot import compile_native as compile_guard
from frontier_c3_anchored_motif_census import compile_native as compile_census
from frontier_c3_guarded_recoloring_hosted import frozen_proposal
from frontier_c3_incremental import _vector

RECT=((0,1,4,5),(0,1,6,7),(2,3,4,5),(2,3,6,7))
HH=((0,1,6,7),(2,3,8,9),(0,1,6,10),(2,4,7,8),(3,5,9,11),(4,5,10,11))
ISOLATED=((0,1,6,7),(0,1,8,9),(2,3,6,7),(2,3,8,9),(4,5,10,11))


def dense(S,I,d):
    cols=[_vector(d,s,P[v]) for s,v in zip(S,I)]
    for k in (1,2,3):
        keys=[tuple(sum(cols[i][c] for i in ids)%5 for c in range(d))
              for ids in combinations(range(len(I)),k)]
        if len(set(keys))!=len(keys):return False
    return True


class FrontierC3GuardedRecoloring(unittest.TestCase):
    def test_literal_all_51_conditional_rows(self):
        for S in (RECT,HH,tuple(tuple(reversed(s[:2]))+tuple(reversed(s[2:])) for s in HH)):
            n=len(S)-1
            E=tuple((tuple(range(n+1)),s,0) for s in signs(n+1))
            for I in ((0,)*n,tuple((i*11+3)%51 for i in range(n))):
                base=literal_final(S,E,I,n)
                for i in range(n):
                    rows=conditional_rows(S,E,I,i,base,range(51))
                    self.assertEqual(rows[I[i]],base)
                    for j in range(51):
                        A=list(I);A[i]=j
                        self.assertEqual(rows[j],literal_final(S,E,A,n))
                    for e in E:
                        p=anchor_pattern(S,e,I,n)
                        expected=literal_final(S,(e,),I,n)
                        self.assertEqual(sum(expected),int(p is not None))
                        if p is not None:self.assertEqual(expected[p],1)

    def test_guard_rejects_zero_objective_old_collision_and_caps(self):
        S=ISOLATED;I=(1,0,0,0)
        self.assertTrue(dense(S,I,12));self.assertFalse(dense(S,(0,)*4,12))
        with TemporaryDirectory() as work:
            exe=compile_guard(work);v=compile_verify(work);c=compile_census(work)
            q=guarded(exe,v,c,work,12,6,S,I,proposals=((0,0),))
            self.assertEqual(q["status"],"COMPLETE")
            self.assertEqual(q["initial_score"],(0,0))
            self.assertEqual(q["final_score"],(0,0))
            self.assertEqual(q["steps"][0]["decision"],"GUARD_REJECT")
            self.assertEqual(q["assignment"],I)
            self.assertEqual(q["final"]["checked"],(4,6,4))
            for kw,reason in ((dict(query_cap=0),"QUERY_CAP"),(dict(work_cap=0),"WORK_CAP")):
                z=guarded(exe,v,c,work,12,6,S,I,proposals=((0,0),),**kw)
                self.assertEqual((z["status"],z["reason"],z["assignment"]),("INCOMPLETE",reason,I))
                self.assertEqual(z["final"]["status"],"VERIFIED")
            # Incorrect initial anchor cannot enter the guarded algorithm.
            with self.assertRaises(ArithmeticError):
                guarded(exe,v,c,work,12,6,S,(0,)*4,proposals=())

    def test_strict_descent_and_independent_all_palette(self):
        S=RECT;I=(0,)*3
        self.assertTrue(dense(S,I,8))
        with TemporaryDirectory() as work:
            exe=compile_guard(work);v=compile_verify(work);c=compile_census(work)
            q=guarded(exe,v,c,work,8,4,S,I,sweeps=4)
            self.assertEqual(q["status"],"COMPLETE")
            self.assertGreater(q["initial_score"][0],0)
            self.assertEqual(q["final_score"],(0,0))
            self.assertTrue(any(x["decision"]=="ACCEPTED" for x in q["steps"]))
            self.assertTrue(dense(S,q["assignment"],8))
            self.assertTrue(all(dense(S,q["assignment"]+(j,),8) for j in range(51)))
            self.assertTrue(all(tuple(x["after_score"])<=tuple(x["before_score"]) for x in q["steps"]))
            z=guarded(exe,v,c,work,8,4,S,I,sweeps=4,eval_cap=0)
            self.assertEqual((z["status"],z["reason"],z["assignment"]),("INCOMPLETE","EVAL_CAP",I))

    def test_frozen_original_unsafe_single_move(self):
        g,d,S,A,moves,c=frozen_proposal()
        self.assertEqual((len(A),len(moves),moves[0]),(768,36,(335,31)))
        self.assertEqual(A[335],22)
        self.assertEqual(c["events"],3143)


if __name__=="__main__":
    unittest.main()
