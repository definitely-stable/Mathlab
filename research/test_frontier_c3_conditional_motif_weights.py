"""Literal exact conditional counts, tower law, small all-anchor construction."""
from fractions import Fraction
from itertools import combinations, product
from tempfile import TemporaryDirectory
import unittest

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector
from frontier_c3_exceptional_mass import flow_table
from frontier_c3_anchored_motif_census import compile_native as compile_census, census
from frontier_c3_conditional_motif_weights import (compile_native, events_from, evaluate,
                                                 universe_small, derandomize)

P=palette()
RECT=((0,1,4,5),(0,1,6,7),(2,3,4,5),(2,3,6,7))
HH=((0,1,6,7),(2,3,8,9),(0,1,6,10),(2,4,7,8),(3,5,9,11),(4,5,10,11))


def literal(S,plus,F,pivot,d):
    free=tuple(i for i,v in enumerate(F) if v<0)
    if len(free)>2:raise ValueError("small dense oracle cap")
    total=0;hist=[0]*51
    for v in product(range(51),repeat=len(free)):
        A=list(F)
        for i,j in zip(free,v):A[i]=j
        z=[0]*d
        for i,s in enumerate(S):
            for c,x in zip(s,P[A[i]]):z[c]=(z[c]+(1 if i in plus else -1)*x)%5
        if not any(z):
            total+=1
            if pivot is not None:hist[A[pivot]]+=1
    return total,tuple(hist) if pivot is not None else ()


def literal_valid(S,I,d):
    X=[_vector(d,s,P[j]) for s,j in zip(S,I)]
    seen=set()
    for k in range(4):
        for ids in combinations(range(len(I)),k):
            x=tuple(sum(X[i][c] for i in ids)%5 for c in range(d))
            if x in seen:return False
            seen.add(x)
    return True


class FrontierC3ConditionalWeights(unittest.TestCase):
    def test_exact_unconditional_and_partial(self):
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for S,d,split in ((RECT,8,4),(HH,12,6)):
                ids=tuple(range(len(S)));table=flow_table(S)["counts"]
                E=tuple((ids,s,w) for s,w in table.items())
                q=evaluate(exe,d,split,S,E,(-1,)*len(S),pivot=len(S)-1)
                self.assertEqual(q["status"],"COMPLETE")
                self.assertEqual(tuple(z["count"] for z in q["rows"]),tuple(table.values()))
                self.assertEqual(sum(q["scores"],Fraction()),51*q["expected"])
                if S==HH:
                    row=next(z for z in q["rows"] if z["plus"]==(0,1,5))
                    self.assertEqual(row["count"],6786)
                    self.assertEqual(row["hist"],(
                        117,156,144,117,156,144,117,117,156,144,117,117,156,156,156,
                        108,117,156,156,108,117,156,156,117,156,108,156,156,117,108,
                        156,156,117,156,156,108,156,117,108,156,117,117,156,117,108,
                        156,117,108,117,117,108))

                for F in ((0,)*(len(S)-2)+(-1,-1),
                          (1,)*(len(S)-2)+(-1,-1),(0,)*len(S)):
                    p=len(S)-1 if F[-1]<0 else None
                    q=evaluate(exe,d,split,S,E,F,pivot=p)
                    self.assertEqual(q["status"],"COMPLETE")
                    for z in q["rows"]:
                        self.assertEqual((z["count"],z["hist"]),literal(S,z["plus"],F,p,d))
                if S==HH:
                    F=(0,0,0,0,-1,-1)
                    q=evaluate(exe,d,split,S,E,F,pivot=5)
                    row=next(z for z in q["rows"] if z["plus"]==(0,1,5))
                    self.assertEqual(row["count"],3)
                    self.assertEqual(tuple(i for i,v in enumerate(row["hist"]) if v),(0,6,10))

    def test_tower_and_caps(self):
        S=RECT;d=8;split=4;ids=tuple(range(4));F=(0,0,-1,-1)
        E=tuple((ids,s,w) for s,w in flow_table(S)["counts"].items())
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            q=evaluate(exe,d,split,S,E,F,pivot=2)
            self.assertGreater(q["trials"],0)
            for p in range(51):
                z=evaluate(exe,d,split,S,E,(0,0,p,-1))
                self.assertEqual(z["expected"],q["scores"][p])
            exact=evaluate(exe,d,split,S,E,F,pivot=2,trial_cap=q["trials"])
            self.assertEqual(exact,q)
            for kw in (dict(trial_cap=q["trials"]-1),dict(event_cap=len(E)-1)):
                z=evaluate(exe,d,split,S,E,F,pivot=2,**kw)
                self.assertEqual(z["status"],"UNKNOWN")
                self.assertIsNone(z["expected"]);self.assertIsNone(z["scores"]);self.assertIsNone(z["rows"])
            with self.assertRaises(ValueError):evaluate(exe,d,split,S,E,F,pivot=0)
            with self.assertRaises(ValueError):evaluate(exe,d,split,S,E+E,F)
            # Pivot outside an event: its score is the unchanged event probability.
            T=S+((0,3,4,7),)
            z=evaluate(exe,d,split,T,E,F+(-1,),pivot=4)
            self.assertEqual(z["scores"],(z["expected"],)*51)

    def test_small_complete_derandomization(self):
        with TemporaryDirectory() as work:
            c=compile_census(work);exe=compile_native(work)
            for S,d,split in ((RECT,8,4),(HH,12,6)):
                self.assertFalse(literal_valid(S,(0,)*len(S),d))
                E=universe_small(c,d,split,S)
                self.assertTrue(E)
                q=derandomize(exe,d,split,S,E)
                self.assertEqual(q["status"],"EVENTS_AVOIDED")
                self.assertLess(q["initial"],1)
                self.assertEqual(q["final"],0)
                self.assertTrue(all(x["after"]<=x["before"] for x in q["trace"]))
                self.assertTrue(literal_valid(S,q["indices"],d))
                self.assertEqual(len(q["trace"]),len(S))
                self.assertNotEqual(q["indices"],(0,)*len(S))
                z=derandomize(exe,d,split,S,E,trial_cap=0)
                self.assertEqual(z["status"],"UNKNOWN")
                self.assertIsNone(z["indices"])

    def test_cross_word_and_reordering(self):
        S=HH;d=12;split=6
        coord={i:(i+58 if i<6 else i+116) for i in range(12)}
        T=tuple(tuple(coord[c] for c in s) for s in S)
        ids=tuple(range(6));E=tuple((ids,s,w) for s,w in flow_table(S)["counts"].items())
        F=(0,0,0,0,-1,-1)
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            a=evaluate(exe,d,split,S,E,F,pivot=5)
            b=evaluate(exe,128,64,T,E,F,pivot=5)
            self.assertEqual((a["expected"],a["scores"],a["rows"]),(b["expected"],b["scores"],b["rows"]))
            perm=(1,0,5,4,3,2);U=tuple(S[i] for i in perm);J=tuple(F[i] for i in perm)
            E2=[]
            for _,s,w in E:
                ss=tuple(i for i,j in enumerate(perm) if j in s)
                if 0 not in ss:ss=tuple(i for i in range(6) if i not in ss)
                E2.append((ids,ss,w))
            b=evaluate(exe,d,split,U,E2,J,pivot=perm.index(5))
            self.assertEqual((a["expected"],a["scores"]),(b["expected"],b["scores"]))


if __name__=="__main__":unittest.main()
