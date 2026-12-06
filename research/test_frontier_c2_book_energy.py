"""Independent literal joins and exact conditional arithmetic falsifiers."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
import unittest

from gio_generalized_gq import model, balanced_ledger
from hyp105_aa4_branch_a_integrated_referee import physical_d6
from frontier_c2_book_energy import (compatible_count, interior, exact_books,
                                     joined_cycle, expanded_low_gate,
                                     expanded_container_gate)


class FrontierBookEnergy(unittest.TestCase):
    def test_exact_join_and_bad_loss(self):
        total=0
        for kind in ("W32","W33","Qminus24","dualQminus42","W34"):
            g=model(kind,"correlated")
            A=set(range(len(g["flags"])))
            if kind=="W34":
                A={i for i in A if i%2==0}
            rows=physical_d6(g,A)
            total+=len(rows)
            x=exact_books(g,A,{l:1 for l in range(1,6)},rows,verify_full=True)
            for key,aa in x["paths"].items():
                l,u,v=key
                bb=x["paths"].get((6-l,u,v),())
                direct=sum(not (interior(a)&interior(b)) for a in aa for b in bb)
                self.assertEqual(direct,x["compatible"][key])
                self.assertEqual(direct,x["membership"][key])
                # Verify one nontrivial compatible join per book at most.
                pair=next(((a,b) for a in aa for b in bb if not interior(a)&interior(b)),None)
                if pair:
                    ids,cyc=joined_cycle(g,A,*pair)
                    self.assertEqual(rows[ids],cyc)
            self.assertEqual(sum(x["membership"].values()),60*len(rows))
            F=dict(list(sorted(rows.items()))[::2])
            y=exact_books(g,A,{l:1 for l in range(1,6)},F)
            self.assertLessEqual(y["lower"]["product"],y["lower"]["compatible"])
            self.assertLessEqual(y["lower"]["compatible"],y["lower"]["membership"])
            self.assertLessEqual(y["lower"]["membership"],len(y["good"]))
            if F!=rows:
                with self.assertRaises(ValueError):
                    exact_books(g,A,{l:1 for l in range(1,6)},F,verify_full=True)
        self.assertGreater(total,0)

    def test_synthetic_typed_compatibility(self):
        u,v=(0,0),(9,9)
        a=(u,(1,1),(2,2),v)
        b=(u,(3,3),(4,4),v)
        c=(u,(1,5),(6,6),v)  # shares first symbol only
        d=(u,(5,2),(7,7),v)  # shares second symbol only
        self.assertEqual(compatible_count([a],[b,c,d]),1)
        self.assertEqual(compatible_count([a,b],[a,b,c,d]),4)
        self.assertEqual(compatible_count([a],[]),0)
        with self.assertRaises(ValueError):
            compatible_count([a,a],[b])
        with self.assertRaises(ValueError):
            interior((u,(1,0),v))

    def test_expanded_gate_exact_arithmetic(self):
        for balance in (1,2):
            z=balanced_ledger(balance,Q(1),Q(1))
            # Deliberately enormous formal r; no actual geometry asserted.
            r=10**1000
            rho=Q(z["rho"])
            for X in (Q(1),Q(50),Q(7,3),Q(10**20)):
                budget=rho*r**4/X
                deleted=budget.numerator//budget.denominator
                a=expanded_low_gate(r,X,deleted,balance)
                self.assertTrue(a["conditional_admissible"])
                self.assertEqual(a["moment_upper"],z["q3"]**2*int(z["L6"])*X*r**6)
                self.assertEqual(a["source_deletion_radius"],budget)
                self.assertLessEqual(a["pencil_loss_upper"],a["selected_lower"])
                self.assertGreaterEqual(a["H"]+1,1)
                self.assertFalse(expanded_low_gate(r,X,deleted+1,balance)["checks"]["scaled_radius"])
                self.assertTrue(a["formal_external_constants"])
        self.assertFalse(expanded_low_gate(2,1,0)["conditional_admissible"])
        with self.assertRaises(ValueError):
            expanded_low_gate(2,Q(1,2),0)

    def test_container_gate_conditional_only(self):
        r=10**1000
        N=(r+1)**2*(r*r+1)
        a=expanded_container_gate(r,r,N,r,10**20,0)
        self.assertTrue(a["low"]["conditional_admissible"])
        self.assertTrue(a["container"]["admissible"])
        self.assertLessEqual(a["container"]["container_size_bound"],N)
        self.assertIsNone(expanded_container_gate(2,2,45,2,1,0)["container"])
        with self.assertRaises(ValueError):
            expanded_container_gate(2,2,46,2,1,0)


if __name__=="__main__":
    unittest.main()
