"""C3 overlapping: exact finite falsifiers, not global GF5 feasibility."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, permutations, product
import unittest

from gio_generalized_gq import model
from frontier_c3_overlapping import (private_gate, introduction_order, greedy_overlap,
    actual_overlap, finite_product, parity_product, density_barrier, overlap_risk,
    interaction_order_barrier)


class FrontierC3Overlapping(unittest.TestCase):
    def test_orders_against_exhaustive(self):
        V=tuple(range(14))
        fixtures=[(tuple(range(6)),tuple(range(4,10)),tuple(range(8,14))),
                  (tuple(range(6)),tuple(range(3,9))),
                  (tuple(range(6)),tuple(range(4,10)),(0,1,6,7,10,11))]
        for E in fixtures:
            independent=False
            for order in permutations(E):
                used=set()
                overlaps=[]
                for e in order:
                    overlaps.append(len(used&set(e)));used.update(e)
                independent|=max(overlaps)<=2
            z=introduction_order(V,E)
            self.assertEqual(z["admissible"],independent)
            p=private_gate(V,E)
            counts=[sum(n==1 for n in Counter(i for e in S for i in e).values())
                    for j in range(2,len(E)+1) for S in combinations(E,j)]
            self.assertEqual(p["minimum"],min(counts))
            if independent:
                self.assertTrue(p["admissible"])
                self.assertGreaterEqual(p["minimum"],8)
            else:
                self.assertTrue(all(sum(i in e and sum(i in f for f in z["stuck"])==1
                                         for i in e)<4 for e in z["stuck"]))
        self.assertIsNone(private_gate(V,fixtures[0],max_edges=2)["admissible"])
        self.assertFalse(introduction_order(V,fixtures[1],fixtures[1])["admissible"])

    def test_actual_motif_extraction(self):
        total=overlap=0
        for kind in ("W32","W33","Qminus24","dualQminus42","W34"):
            g=model(kind,"correlated")
            A=set(range(len(g["flags"])))
            if kind=="W34":
                A={i for i in A if i%2==0}
            z=actual_overlap(g,A)
            total+=len(z["edges"])
            overlap+=sum(z["overlaps"])
            self.assertTrue(z["admissible"])
            self.assertTrue(all(set(e)<=A and e in z["classes"] for e in z["edges"]))
            self.assertTrue(all(len(set(e)&set(z["used"]))>2 for e in z["remaining"]))
            small=z["edges"][:6]
            self.assertTrue(private_gate(A,small)["admissible"])
            self.assertEqual(introduction_order(A,small)["admissible"],True)
        self.assertGreater(total,0)
        self.assertGreater(overlap,0)

    def test_literal_binary_product_and_marginals(self):
        E=tuple(range(6));F=tuple(range(4,10))
        V=tuple(range(10))
        table={x:1+(-1)**sum(x) for x in product(range(2),repeat=6)}
        factors={E:table,F:table}
        z=finite_product(2,V,factors,E)
        self.assertEqual(z["normalizer"],1)
        self.assertEqual(z["marginal"],table)
        for T in ((),(0,1,4,5,8),(0,1,2,6,7,8),F):
            x=finite_product(2,V,factors,T)
            self.assertEqual(x["normalizer"],1)
            if T==F:
                self.assertEqual(x["marginal"],table)
            else:
                self.assertEqual(set(x["marginal"].values()),{1})
        # Conditional law of four new owners given both shared values is normalized.
        for a,b in product(range(2),repeat=2):
            self.assertEqual(sum(table[(a,b)+x] for x in product(range(2),repeat=4)),16)
        with self.assertRaises(ValueError):
            finite_product(2,V,factors,max_states=10)

    def test_three_overlap_and_cycle_counterexamples(self):
        E=tuple(range(6));F=tuple(range(3,9))
        T=tuple(sorted(set(E)^set(F)))
        table={x:1+(-1)**sum(x) for x in product(range(2),repeat=6)}
        z=finite_product(2,range(9),{E:table,F:table},T)
        self.assertEqual(z["normalizer"],1)
        self.assertEqual(z["marginal"],table)
        self.assertFalse(private_gate(range(9),[E,F])["admissible"])
        ids={e:i for i,e in enumerate(combinations(range(7),2))}
        edges=tuple(tuple(i for e,i in ids.items() if v in e) for v in range(7))
        self.assertTrue(all(len(set(a)&set(b))==1 for a,b in combinations(edges,2)))
        self.assertFalse(private_gate(range(21),edges)["admissible"])
        p=parity_product(range(21),edges)
        self.assertEqual(p["normalizer"],2)
        self.assertEqual(len(p["coefficients"]),64)
        self.assertEqual(set(p["coefficients"].values()),{2})
        self.assertFalse(introduction_order(range(21),edges)["admissible"])

    def test_global_barrier_arithmetic(self):
        z=density_barrier([(Q(1,8),Q(0)),(Q(1,4),Q(1,8)),(Q(1,3),Q(1,3))])
        self.assertEqual(z["chi_square_lower"],Q(1,7)+Q(1,12))
        self.assertEqual(z["density_sup_lower"],1+Q(1,7)+Q(1,12))
        z=overlap_risk(2,3,N=20)
        self.assertEqual(z["R3_decrease"],Q(2*54162+3*53838,51**6))
        self.assertGreater(z["chi_square_lower"],z["R3_decrease"])
        with self.assertRaises(ValueError):
            overlap_risk(2,3,N=9)
        blocks=[tuple(range(6*i,6*i+6)) for i in range(4)]
        self.assertEqual(interaction_order_barrier(range(24),blocks)["minimum_interaction_order"],4)
        with self.assertRaises(ValueError):
            interaction_order_barrier(range(24),[range(6),range(1,7)])
        # Anchored difference on three binary abstract block coordinates.
        # Hard zero at block value 0: f=8*product x_i, normalization one.
        for x in product(range(2),repeat=3):
            mixed=sum((-1)**len(S)*8*int(all(x[i] if i not in S else 0 for i in range(3)))
                      for k in range(4) for S in combinations(range(3),k))
            self.assertEqual(mixed,8*int(all(x)))
            low=sum((-1)**len(S)*sum((x[i] if i not in S else 0) for i in range(3))
                    for k in range(4) for S in combinations(range(3),k))
            self.assertEqual(low,0)


if __name__=="__main__":
    unittest.main()
