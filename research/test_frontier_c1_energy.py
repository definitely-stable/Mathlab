"""Independent small GF5 finite falsifiers for C1, not asymptotic proof."""
from collections import Counter
from itertools import combinations, product
from fractions import Fraction
import unittest

from frontier_c1_energy import (
    PALETTE, energy_ledger, fourier_energy, sparse_support_gate, gq_columns
)
from gio_generalized_gq import model


def literal_sum(a, ix):
    return tuple(sum(a[i][j] for i in ix) % 5 for j in range(len(a[0])))


def direct(a, k):
    ordered = Counter(literal_sum(a, ids)
                      for ids in product(range(len(a)), repeat=k))
    subsets = list(combinations(range(len(a)), k))
    sums = [literal_sum(a, ids) for ids in subsets]
    energy = sum(x*x for x in ordered.values())
    injective = sum(x*x for x in Counter(sums).values()) * (4 if k == 2 else 36)
    trades = sum(sums[i] == sums[j] and not set(subsets[i]).intersection(subsets[j])
                 for i, j in combinations(range(len(subsets)), 2))
    return energy, injective, trades


class FrontierC1(unittest.TestCase):
    def test_exact_all_masks_and_fourier(self):
        points = ((0,0),(1,0),(2,0),(3,0),(0,1),(1,1),(2,1),(0,2))
        for mask in range(256):
            a = tuple(v for i, v in enumerate(points) if mask >> i & 1)
            if not a:
                with self.assertRaises(ValueError):
                    energy_ledger(a)
                continue
            x = energy_ledger(a)
            for k in (2,3):
                e, i, t = direct(a,k)
                self.assertEqual((x[f"E{k}"],x[f"I{k}"],x[f"T{k}"]),(e,i,t))
                self.assertEqual(fourier_energy(a,k),e)
                self.assertEqual(x[f"I{k}_identity"],i)
            self.assertEqual(x["E2"],x["E2_identity"])

    def test_repeated_side_not_trade(self):
        x = energy_ledger(((0,), (1,), (2,)))
        self.assertEqual((x["E2"],x["P"],x["T2"]), (19,1,0))
        self.assertGreater(x["E3"],x["I3"])

    def test_disjoint_support_exact_and_overlapping(self):
        a = tuple(tuple(int(i//4 == k) for i in range(24)) for k in range(6))
        x = sparse_support_gate(a)
        self.assertEqual((x["delta"],x["D"],x["D_lower"]), (1,30,30))
        self.assertEqual((x["sumset"],x["E2"]), (21,66))
        self.assertEqual(x["K"], Fraction(7,2))
        b = tuple(tuple(1 if i in s else 0 for i in range(8))
                  for s in combinations(range(8),4))
        y = sparse_support_gate(b)
        self.assertEqual(y["max_weight8_rep"],70)
        self.assertEqual(y["weight8_representations"],y["D"])
        self.assertLessEqual(y["E2"],y["E2_sharp_bound"])

    def test_literal_gq_support_and_load(self):
        self.assertEqual(len(PALETTE),51)
        for name in ("W32","W33","Qminus24","dualQminus42","W34"):
            g = model(name,"correlated")
            a = gq_columns(g)
            self.assertEqual(len(a),len(g["flags"]))
            self.assertTrue(all(sum(v) % 5 == 4 for v in a))
            self.assertEqual(len(set(a)),len(a))
            for v,(p,l) in zip(a,g["flags"]):
                expected = set(g["f"][p]) | {g["aP"]+i for i in g["g"][l]}
                self.assertEqual({i for i,x in enumerate(v) if x},expected)
            x = sparse_support_gate(a)
            self.assertLessEqual(x["delta"],max((g["aP"]-1)*(g["t"]+1),
                                               (g["aL"]-1)*(g["s"]+1)))
            self.assertEqual(x["weight8_representations"],x["D"])
            self.assertGreaterEqual(x["D"],x["D_lower"])
            self.assertGreaterEqual(x["K"],x["K_lower"])
            self.assertLessEqual(x["max_weight8_rep"],70)
            self.assertLessEqual(x["E2"],x["E2_sharp_bound"])
            self.assertLessEqual(x["E2"],x["E2_bound"])
            # Independent exact sumset and full pair energy in smaller cases.
            if name == "W32":
                e, _, _ = direct(a,2)
                self.assertEqual(x["E2"],e)
                self.assertEqual(energy_ledger(a[:10])["I3"],
                                 direct(a[:10],3)[1])

    def test_reject_invalid_domain(self):
        for a in ([],[(1,),(1,)],[(5,)],[(1,0),(1,)],[(True,)]):
            with self.assertRaises(ValueError):
                energy_ledger(a)
        for a in ([(1,1,1,0)],[(1,1,1,1),(2,1,1,1)]):
            with self.assertRaises(ValueError):
                sparse_support_gate(a)
        with self.assertRaises(ValueError):
            fourier_energy([(1,1,1,1)],2)


if __name__ == "__main__":
    unittest.main()
