"""F16-E2: reversal, overlapping blockers and exact integer-power LOW gate."""
import unittest
from itertools import combinations
from fractions import Fraction
from gio_t3c2_partial_books import make_model, selected_mask
from test_gio_t3f16e1_inner_walk_multiplicity import actual_blockers, verify, energy
from test_gio_t3f16c_mixed_book_cauchy import audit


class TestFourInnerBlockers(unittest.TestCase):
    def test_reversal_and_overlapping_union_all_small_graphs(self):
        edges=list(combinations(range(5),2))
        overlap=0
        for mask in range(1<<len(edges)):
            adj={v:set() for v in range(5)}
            for i,(v,w) in enumerate(edges):
                if mask>>i&1:
                    adj[v].add(w);adj[w].add(v)
            W={(u,v,w,z) for u in adj for v in adj[u] for w in adj[v] for z in adj[w]}
            W={t for t in W if len(set(t))==4 and (t[0]+t[-1])%2==0}
            a={t for t in W if t[1]%2==0}
            b={t for t in W if t[1]<3}
            c={t for t in W if t[2]%2==0}
            d={t for t in W if t[2]<3}
            assert {t[::-1] for t in a}==c
            assert {t[::-1] for t in b}==d
            assert len(a|b|c|d)<=2*len(a)+2*len(b)
            overlap+=len(a&b)
        self.assertGreater(overlap,0)

    def test_actual_original_four_positions(self):
        for name,labels,mask in (("W32","lex","full"),("W32","lex","mixed"),
                                 ("W33","correlated","mixed"),
                                 ("switchedDoubleW32","correlated","mixed"),
                                 ("dualQminus42","lex","mixed"),
                                 ("W32","lex","empty_core")):
            m=make_model(name,labels)
            A,C=selected_mask(m,mask)
            adj,hits=actual_blockers(m,A,C)
            for i,side in enumerate(("point","line")):
                B=audit(m["flags"],m["f"],m["g"],A,C,side)[0]
                self.assertEqual({t[::-1] for t in hits[i]},hits[i+2])
                verify(adj,hits[i],B)
                verify(adj,hits[i+2],B)
            self.assertLessEqual(len(set.union(*hits)),2*len(hits[0])+2*len(hits[1]))

    def test_exact_low_gate_boundary(self):
        # On r=k^8 the root-free exponent certificate is attained exactly.
        for k in (1,2,3,7):
            r=k**8
            for BK,T,L in ((1,1,1),(4,9,16),(9,4,25)):
                from math import isqrt
                i=isqrt(BK*T*L)*k**47
                self.assertLessEqual(i**8,BK**4*T**4*L**4*r**47)
                eps=Fraction(4*i,r**6)
                self.assertEqual(4**8*BK**4*T**4*L**4,eps**8*r)
                self.assertEqual(4*i,eps*r**6)
                self.assertLess((eps*Fraction(99,100))**8*r,4**8*BK**4*T**4*L**4)


if __name__=="__main__":
    unittest.main()
