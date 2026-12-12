import unittest
from fractions import Fraction
from itertools import product
from math import log
from gio_coefficient_entropy import certificate, disjoint_ledger, fractional_ledger


class CoefficientEntropyTests(unittest.TestCase):
    def test_exact_disjoint_count_and_cartesian_bound(self):
        ledger = disjoint_ledger(5, [(0,1),(2,3)], [1,1], palette=2, width=2)
        valid = [x for x in product(range(2), repeat=5)
                 if x[:2] != (1,1) and x[2:4] != (1,1)]
        self.assertEqual(len(valid), int(ledger["selected_event_support_upper"]))
        self.assertEqual(Fraction(len(valid),32), Fraction(ledger["reference_avoidance_upper"]))
        domains = [(0,), (1,), (0,1)]
        best = 0
        for box in product(domains, repeat=5):
            if all(x in valid for x in product(*box)):
                best = max(best, len(list(product(*box))))
        self.assertEqual(best, int(ledger["cartesian_volume_upper"]))
        self.assertEqual(best, 8)
        self.assertEqual(Fraction(ledger["kl_lower_nats_rational"]), Fraction(1,2))
        self.assertGreater(log(32/len(valid)), Fraction(1,2))

    def test_overlap_not_independent(self):
        with self.assertRaises(ValueError):
            disjoint_ledger(3, [(0,1),(1,2)], [1,1], palette=2, width=2)
        valid = [x for x in product(range(2), repeat=3)
                 if x[:2] != (1,1) and x[1:] != (1,1)]
        self.assertNotEqual(Fraction(len(valid),8), Fraction(3,4)**2)
        ledger = fractional_ledger(3, [((0,1),Fraction(1,2),1),
                                      ((1,2),Fraction(1,2),1)], palette=2)
        self.assertEqual(ledger["loads"], ["1/2","1","1/2"])
        self.assertLessEqual(Fraction(ledger["kl_lower_nats_rational"]), log(8/len(valid)))

    def test_fractional_triangle(self):
        rows = [((0,1),Fraction(1,2),1), ((1,2),Fraction(1,2),1),
                ((0,2),Fraction(1,2),1)]
        result = fractional_ledger(3, rows, palette=2)
        self.assertEqual(Fraction(result["kl_lower_nats_rational"]), Fraction(3,8))
        # At most one 1: four valid tuples; overlapping product would be wrong.
        self.assertLessEqual(Fraction(3,8), log(2))
        with self.assertRaises(ValueError):
            fractional_ledger(3, rows+[((0,),Fraction(1,10),1)], palette=2)

    def test_uniform_marginals_vs_bias(self):
        # Uniform parity constraint has uniform proper marginals but avoids
        # half the tuples; a point mass instead spends only marginal deficit.
        valid = [x for x in product(range(2), repeat=6) if sum(x)%2 == 0]
        self.assertEqual(len(valid), 32)
        for i in range(6):
            projected = {x[:i]+x[i+1:] for x in valid}
            self.assertEqual(len(projected), 32)
        self.assertAlmostEqual(6*log(2)-log(len(valid)), log(2))
        self.assertAlmostEqual(6*log(2)-6*log(2), 0)

    def test_empty_and_malformed(self):
        z = disjoint_ledger(3, [], [], palette=2, width=2)
        self.assertEqual(z["selected_event_support_upper"], "8")
        self.assertEqual(z["reference_avoidance_upper"], "1")
        for blocks, counts in [([(0,0)],[1]), ([(0,3)],[1]), ([(True,1)],[1]),
                               ([(0,1)],[0]), ([(0,1)],[5]), ([(0,1)],[])]:
            with self.assertRaises(ValueError):
                disjoint_ledger(3, blocks, counts, palette=2, width=2)

    def test_genuine_original_motifs(self):
        cert = certificate()
        self.assertFalse(cert["general_ASET_exponent"])
        cases = {c["scheme"]:c for c in cert["cases"]}
        self.assertEqual([(cases[s]["D6"],cases[s]["produced_BBo"])
                          for s in ("lex","reverse","correlated")], [(15,2),(3,0),(1,0)])
        for c in cases.values():
            self.assertGreater(len(c["packing"]),0)
            self.assertEqual(len({i for s in c["packing"] for i in s}),6*len(c["packing"]))
            self.assertEqual(Fraction(c["ledger"]["kl_lower_nats_rational"]),
                             Fraction(5175*len(c["packing"]),51**6))


if __name__ == "__main__":
    unittest.main()
