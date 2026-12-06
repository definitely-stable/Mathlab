"""Independent finite falsifiers for C2-mixed; no extrapolation."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from math import comb
import unittest

from gio_generalized_gq import model
from frontier_c2_anchor import anchor_projection_table
from frontier_c2_mixed import (pencil_tables,bad_endpoint_pairs,core_conflict_cap,
                               mixed_bounds,mixed_certificate,container_gate)


class FrontierC2Mixed(unittest.TestCase):
    def test_pencil_moments_and_bad_loss(self):
        for kind in ("W32","W33","Qminus24","dualQminus42","W34"):
            g=model(kind,"correlated")
            P,L,SP,SL=pencil_tables(g)
            # Direct ordered incidence-pair count, independent of pencil counters.
            ecP=sum(len(set(g["f"][p])&set(g["f"][q]))
                    for pts in g["lines"] for p,q in combinations(pts,2))
            ecL=sum(len(set(g["g"][l])&set(g["g"][z]))
                    for lines in g["on"] for l,z in combinations(lines,2))
            N=len(g["flags"])
            self.assertEqual((SP,SL),(2*N+2*ecP,2*N+2*ecL))
            for H in (1,2,3,max(g["s"],g["t"])+1):
                bad,charge,upper=bad_endpoint_pairs(g,H)
                direct=set()
                for (q,z),(p,l) in g["projection"].items():
                    if (any(sum(x in g["f"][i] for i in g["lines"][l])>H
                            for x in g["f"][q]) or
                        any(sum(y in g["g"][j] for j in g["on"][p])>H
                            for y in g["g"][z])):
                        direct.add((q,z))
                self.assertEqual(bad,direct)
                self.assertLessEqual(len(bad),charge)
                self.assertLessEqual(charge,upper)

    def test_actual_mixed_roles_and_retention(self):
        nonempty=0
        for kind in ("W32","W33","Qminus24","dualQminus42","W34"):
            g=model(kind,"correlated")
            A=set(range(len(g["flags"])))
            if kind=="W34":
                A={i for i in A if i%3==0}
            C=set(A) if kind=="W32" else {i for i in A if i%2==0}
            for cap in (2,None):
                x=mixed_certificate(g,A,C,cap)
                nonempty+=len(x["after"])
                table=anchor_projection_table(g)
                self.assertEqual(x["after"],tuple(row for row in x["before"]
                                                  if table[row[2]] not in x["bad"]))
                self.assertLessEqual(len(x["before"])-len(x["after"]),x["loss_upper"])
                if cap is None:
                    self.assertGreaterEqual(2*len(x["after"]),len(x["before"]))
                c11=Counter()
                c22=Counter()
                for ids,res,anc in x["after"]:
                    self.assertTrue(set(res)<=C and set(anc)<=A)
                    c11.update((r,a) for r in res for a in anc)
                    c22.update((rr,aa) for rr in combinations(res,2)
                               for aa in combinations(anc,2))
                self.assertEqual(max(c11.values(),default=0),x["actual_roles"].get((1,1),0))
                self.assertEqual(max(c22.values(),default=0),x["actual_roles"].get((2,2),0))
                self.assertLessEqual(max(c11.values(),default=0),x["bounds"]["M11"])
                self.assertLessEqual(max(c22.values(),default=0),x["bounds"]["M22"])
                if x["container_gate"]:
                    self.assertFalse(x["container_gate"]["admissible"])
        self.assertGreater(nonempty,0)

    def test_neighbor_cliques(self):
        for kind in ("W32","Qminus24","dualQminus42"):
            g=model(kind,"lex")
            for C in (range(len(g["flags"])),range(0,len(g["flags"]),2),()):
                x=core_conflict_cap(g,C)
                self.assertLessEqual(x["max_symbol_neighbors"],x["K"]+1)
                self.assertLessEqual(x["max_symbol_neighbors"],x["d"])

    def test_exact_gate_and_scaling(self):
        # Formal large-order size/codegree inputs, NOT actual GQ enumerations.
        for r in (2,17,10**5,10**15):
            N=r**4
            e=r**6
            upper={1:r*r,2:r,3:r,4:1,5:1,6:1}
            g=container_gate(N,e,upper,r)
            self.assertLessEqual(g["u"]**5,r*r)
            self.assertGreater((g["u"]+1)**5,r*r)
            self.assertEqual(g["B"],6)
            self.assertEqual(g["tau"],Q(1152*g["B"],g["u"]))
            for j in upper:
                self.assertLessEqual(upper[j],g["rhs"][j])
            self.assertEqual(g["admissible"],g["tau"]<1)
            if g["admissible"]:
                self.assertLessEqual(g["container_size_bound"],Q(N)*(1-Q(1,2*g["B"])))
        self.assertTrue(container_gate(10**60,10**90,{1:10**30,2:10**15,3:10**15,4:1,5:1,6:1},10**15)["admissible"])
        with self.assertRaises(ValueError):
            container_gate(6,0,{j:1 for j in range(1,7)},2)
        with self.assertRaises(ValueError):
            mixed_bounds(2,2,1,-1,2)


if __name__=="__main__":
    unittest.main()
