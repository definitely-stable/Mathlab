"""C3 finite falsifiers; no large-order extrapolation."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
import unittest

from gio_generalized_gq import model
from gio_resilience import source_first_d6,source_first_bbo
from frontier_c2_d6_heavy import conflict_graph
from frontier_c3_conflict_palette import (separated_pack,c4_lower,palette,
    typed_supports,dual_edges,signs,seed_rows,probability_bound,verified_table,verify_table,
    actual_pack)


class FrontierC3(unittest.TestCase):
    def test_generic_separation(self):
        V=tuple(range(24))
        E=tuple(tuple(range(i,i+3)) for i in range(0,24,3))
        J=((0,3),(6,9),(12,15),(18,21))
        # Robust under <=7 deletions because eight disjoint motifs.
        x=separated_pack(V,E,J,1,q=7,k=3)
        self.assertEqual(len(x["edges"]),4)
        self.assertGreaterEqual(len(x["edges"]),x["conditional_lower"])
        union=set(i for e in x["edges"] for i in e)
        self.assertFalse(any(set(p)<=union for p in J))
        self.assertTrue(all(set(e)&set(x["blocked"]) for e in E))
        y=separated_pack(V,E,J,0,q=7,k=3)
        self.assertEqual(len(y["high"]),8)
        self.assertIsNone(y["conditional_lower"])
        self.assertEqual(c4_lower(1000,[10]*6),940)
        with self.assertRaises(ValueError):
            separated_pack(V,E,[(0,1)],1,k=3)
        with self.assertRaises(ValueError):
            separated_pack(V,E,[(0,3),(3,0)],1,k=3)

    def test_actual_conflicts_and_connected_support(self):
        total=0
        for kind in ("W32","W33","Qminus24","dualQminus42","W34"):
            g=model(kind,"correlated")
            A=set(range(len(g["flags"])))
            if kind=="W34":
                A={i for i in A if i%2==0}
            J=conflict_graph(g,range(len(g["flags"])))
            K=max(map(len,J.values()))
            x=actual_pack(g,K,A)
            total+=len(x["edges"])
            V={i for e in x["edges"] for i in e}
            self.assertEqual(len(V),6*len(x["edges"]))
            self.assertTrue(V<=A)
            self.assertFalse(any(J[i]&V for i in V))
            supports={i:set(typed_supports(g,e)[j]) for e in x["edges"] for j,i in enumerate(e)}
            self.assertTrue(all(len(supports[i]&supports[j])<=2 for i,j in combinations(V,2)))
            self.assertTrue(all(set(e)&set(x["blocked"]) for e in x["classes"]))
        self.assertGreater(total,0)

    def test_seed_pair_marginals(self):
        rows=seed_rows()
        self.assertEqual(len(rows),7803)
        for i,j in combinations(range(6),2):
            c=Counter((r[i],r[j]) for r in rows)
            self.assertEqual(len(c),2601)
            self.assertEqual(set(c.values()),{3})
        self.assertEqual(len(signs()),10)
        self.assertEqual(probability_bound()["expected_bad_upper"],Q(7803*10*4**7,51**6))
        self.assertLess(probability_bound()["expected_bad_upper"],1)

    def test_literal_safe_tables_both_classes(self):
        examples={}
        for kind in ("W32","W33","Qminus24","dualQminus42"):
            g=model(kind,"correlated")
            A=set(range(len(g["flags"])))
            for name,rows in (("D6",source_first_d6(g,A)),("BBo",source_first_bbo(g,A))):
                if rows and name not in examples:
                    examples[name]=typed_supports(g,min(rows))
            if len(examples)==2:
                break
        self.assertEqual(set(examples),{"D6","BBo"})
        P=palette()
        for name,supports in examples.items():
            z=verified_table(supports,seed=7)
            rows=z["rows"]
            self.assertTrue(verify_table(supports,rows))
            # Independent signed sums from all original typed symbols.
            coordinates=sorted({c for s in supports for c in s})
            for row in rows:
                a=[dict(zip(s,P[i])) for s,i in zip(supports,row)]
                for plus_tail in combinations(range(1,6),2):
                    plus={0,*plus_tail}
                    self.assertTrue(any(sum((1 if j in plus else -1)*a[j].get(c,0)
                                            for j in range(6))%5 for c in coordinates))
            # Proper nonempty subsets always expose a unique symbol.
            for j in range(1,6):
                for I in combinations(range(6),j):
                    self.assertIn(1,Counter(c for i in I for c in supports[i]).values())
            broken=list(rows)
            broken[0]=broken[1]
            with self.assertRaises(ValueError):
                verify_table(supports,broken)
        with self.assertRaises(ValueError):
            dual_edges([tuple(range(4))]*6)


if __name__=="__main__":
    unittest.main()
