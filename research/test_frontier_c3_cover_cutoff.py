"""Exhaustive independent choice oracle and actual native differential checks."""
from itertools import combinations, product
from copy import deepcopy
from tempfile import TemporaryDirectory
import unittest

from frontier_c3_cover_cutoff import compile_native, replay, compare_cutoff
from frontier_c3_structural_delta import compile_native as old_compile, replay as old_replay
from test_frontier_c3_structural_delta import FORCED,F_I,RECT,HH,anchor,dense,geo,counts

E=tuple(combinations(range(6),2))
STARS=tuple(tuple(i for i,e in enumerate(E) if u in e) for u in range(6))


def lazy(w,bound):
    best=bound;winner=None;cache={};adds=0
    for u,s in enumerate(STARS):
        if not best:break
        cost=0
        for j in s:
            if j not in cache:cache[j]=w[j]
            cost+=cache[j];adds+=1
            if cost>=best:break
        else:
            if cost<best:best=cost;winner=u
    return best,winner,len(cache),adds


class FrontierC3CoverCutoff(unittest.TestCase):
    def test_exhaustive_choice_and_ties(self):
        for w in product((0,1),repeat=15):
            costs=[sum(w[j] for j in s) for s in STARS]
            for bound in range(7):
                best=min([bound]+costs)
                want=(best,None if best==bound else costs.index(best))
                a,b,p,q=lazy(w,bound)
                self.assertEqual((a,b),want)
                self.assertTrue(p<=15 and p<=q<=2*p)
        self.assertEqual(lazy((0,)*15,1),(0,0,5,5))
        self.assertEqual(lazy((10,)*15,1)[:2],(1,None))
        self.assertEqual(lazy((10,)*15,60)[:2],(50,0))

    def test_native_accepted_and_baseline(self):
        with TemporaryDirectory() as work:
            exe=compile_native(work);old=old_compile(work)
            S,I=FORCED,F_I;d=12
            for m in (1,13,14):
                g=geo(S,d);a=anchor(S,I,m,d)
                self.assertIsNone(dense(S,I,d))
                p,s,c=[replay(exe,g,I,m,6,anchor=a,mode=mode)
                       for mode in ("parent","star","cutoff")]
                result=compare_cutoff(p,s,c)
                self.assertEqual(result["checked"],counts(len(I)))
                z=old_replay(old,g,I,m,6,anchor=a)
                self.assertEqual(z["ledger"],s["ledger"])
                self.assertEqual(z["steps"],s["steps"])
                if m<14:
                    self.assertGreater(s["ledger"]["star_selected"],0)
                    self.assertGreaterEqual(result["probe_reduction"],0)
                    self.assertGreaterEqual(result["addition_reduction"],0)
                    bad=deepcopy(c);bad["steps"][-1]["star_probes"]=s["steps"][-1]["star_probes"]+1
                    with self.assertRaises(ArithmeticError): compare_cutoff(p,s,bad)
                else:
                    self.assertEqual(c["ledger"]["work"],0)

    def test_collisions_caps_and_identity(self):
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for S,d,m,split in ((RECT,8,3,4),(HH,12,5,6)):
                I=(0,)*len(S);g=geo(S,d);a=anchor(S,I,m,d)
                s=replay(exe,g,I,m,split,anchor=a,mode="star")
                c=replay(exe,g,I,m,split,anchor=a,mode="cutoff")
                self.assertEqual(s["status"],"COLLISION")
                self.assertEqual(c["status"],"COLLISION")
                self.assertEqual(c["witness"],s["witness"])
                self.assertIsNone(c["checked"])
            S,I=FORCED,F_I;g=geo(S,12);a=anchor(S,I,13,12)
            c=replay(exe,g,I,13,6,anchor=a,mode="cutoff")
            self.assertGreater(c["ledger"]["star_probes"],0)
            for kw in (dict(selection_cap=c["ledger"]["star_probes"]-1),
                       dict(budget=c["ledger"]["work"]-1),dict(pair_cap=0)):
                z=replay(exe,g,I,13,6,anchor=a,mode="cutoff",**kw)
                self.assertEqual((z["status"],z["checked"]),("UNKNOWN",None))
            z=replay(exe,g,I,13,6,anchor=a,mode="cutoff",
                     selection_cap=c["ledger"]["star_probes"],budget=c["ledger"]["work"])
            self.assertEqual(z["ledger"],c["ledger"])
            bad=deepcopy(a);bad["identity"]["source_sha256"]="0"*64
            with self.assertRaises(ArithmeticError):replay(exe,g,I,13,6,anchor=bad,mode="cutoff")


if __name__=="__main__":
    unittest.main()
