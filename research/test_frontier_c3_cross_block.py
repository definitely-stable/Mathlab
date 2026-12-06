"""C3-cross-block independent finite falsifiers."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
import unittest

from gio_generalized_gq import model
from gio_resilience import source_first_d6, source_first_bbo
from hyp105_aa4_branch_a_integrated_referee import gf5_nonzero_flows
from frontier_c3_conflict_palette import typed_supports, palette, signs, bad_assignment
from frontier_c3_cross_block import (DEN,checked_dual,fibre_certificate,forbidden_rows,
    kernel_numerator,kernel_matvec,repair_iterate,density_interval,block_profile,risk_ledger)


class FrontierC3Cross(unittest.TestCase):
    def test_exact_fibre_and_zero_marginal(self):
        z=fibre_certificate()
        self.assertEqual(z["R"],Q(46875109376,100000000000))
        self.assertLess(z["R"],Q(1,2))
        self.assertGreater(z["density_lower"],0)
        self.assertLess(z["density_upper"],2)
        b=(1,2,3,4,5,6)
        for axis in range(6):
            for fixed in ((0,)*6,b,(1,0,3,0,5,0)):
                x=list(fixed)
                total=0
                for a in range(51):
                    x[axis]=a
                    total+=kernel_numerator(x,b)
                self.assertEqual(total,0)
        self.assertEqual(kernel_numerator(b,b),DEN)

    def test_full_literal_forbidden_census(self):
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
            edges=checked_dual(supports)
            x=forbidden_rows(supports)
            self.assertEqual(x["total"],54162 if name=="D6" else 53838)
            es=[(a[0],b[0]) for a,b in edges]
            expected=tuple(gf5_nonzero_flows(es,{i for i,s in enumerate(sig) if s==1})
                           for sig in signs())
            self.assertEqual(x["sign_counts"],expected)
            self.assertEqual(len(set(x["rows"])),sum(expected))
            # Independently validate each forbidden tuple and relative-sign uniqueness.
            for row in x["rows"]:
                patterns=tuple(P[i] for i in row)
                self.assertTrue(bad_assignment(patterns,edges))
            # Every five-coordinate fibre of the full forbidden census is a singleton.
            for omit in range(6):
                self.assertEqual(len({row[:omit]+row[omit+1:] for row in x["rows"]}),x["total"])
            # Independent signed-coordinate sums on a deterministic nontrivial subset.
            coords=sorted({c for s in supports for c in s})
            for row in x["rows"][::211]:
                columns=[dict(zip(s,P[i])) for s,i in zip(supports,row)]
                count=sum(all(sum(sig[j]*columns[j].get(c,0) for j in range(6))%5==0
                              for c in coords) for sig in signs())
                self.assertEqual(count,1)
            # Finite matrix-free product on a bounded subset, not a complete solver.
            B=x["rows"][::997]
            weights=tuple((i%7)-3 for i in range(len(B)))
            self.assertEqual(kernel_matvec(B,weights),
                             tuple(sum(w*kernel_numerator(a,b) for b,w in zip(B,weights)) for a in B))
            for q in (0,1,3):
                state=repair_iterate(B,q)
                self.assertEqual(state["denominator"],DEN**q)
                self.assertEqual(state["coefficient_error"],fibre_certificate()["R"]**(q+1)/(1-fibre_certificate()["R"]))
            # A complete census supports even the zeroth-iterate certified density.
            state=repair_iterate(x["rows"],0)
            self.assertEqual(density_interval(state,x["rows"][0]),(Q(0),Q(0)))
            bad=set(x["rows"])
            safe=next(row for row in product(range(2),repeat=6) if row not in bad)
            lo,hi=density_interval(state,safe)
            self.assertTrue(0<lo<=hi<2)

    def test_matrix_step_against_literal(self):
        B=((0,0,0,0,0,0),(1,1,1,1,1,1),(0,0,0,0,1,1))
        z=repair_iterate(B,2)
        a=[Q(1)]*len(B)
        for _ in range(2):
            a=[1-sum(Q(kernel_numerator(x,y),DEN)*v for j,(y,v) in enumerate(zip(B,a)) if i!=j)
               for i,x in enumerate(B)]
        self.assertEqual(tuple(Q(w,z["denominator"]) for w in z["weights"]),tuple(a))
        self.assertEqual(kernel_matvec(B,[2,-1,4],[(2,)*6]),
                         (sum(w*kernel_numerator((2,)*6,b) for b,w in zip(B,[2,-1,4])),))
        with self.assertRaises(ValueError):
            kernel_matvec([B[0],B[0]],[1,1])

    def test_all_block_profiles(self):
        blocks=tuple(tuple(range(6*i,6*i+6)) for i in range(3))
        seen4=set()
        seen6=set()
        for k in (4,6):
            for a in combinations(range(21),k):
                z=block_profile(a,blocks)
                expected=any(set(a)==set(b) for b in blocks)
                self.assertEqual(z["internal_3v3_suppressed"],expected)
                self.assertEqual(z["iid_joint"],not expected)
                self.assertEqual(sum(z["profile"]),k)
                (seen4 if k==4 else seen6).add(z["profile"])
        # All abstract profiles realizable by six independent blocks:
        def parts(n,cap):
            if not n:
                yield ()
            for j in range(min(n,cap),0,-1):
                for rest in parts(n-j,j):
                    yield (j,)+rest
        many=tuple(tuple(range(6*i,6*i+6)) for i in range(6))
        for k in (4,6):
            for p in parts(k,k):
                a=tuple(j for i,v in enumerate(p) for j in many[i][:v])
                z=block_profile(a,many)
                self.assertEqual(z["profile"],p)
                self.assertEqual(z["iid_joint"],p!=(6,))
        self.assertEqual(seen4,{(4,),(3,1),(2,2),(2,1,1),(1,1,1,1)})
        self.assertEqual(seen6,set(parts(6,6)))
        self.assertIn((1,1,1,1,1,1),seen6)
        self.assertEqual(len(seen6),11)

    def test_risk_arithmetic(self):
        z=risk_ledger(2,3,N=100,R2_iid=Q(7,5),R3_iid=Q(8,3))
        self.assertEqual(z["decrease"],Q(2*54162+3*53838,51**6))
        self.assertEqual(z["R2_repair"],Q(7,5))
        self.assertEqual(z["R3_repair"],Q(8,3)-z["decrease"])
        self.assertLessEqual(z["decrease"],z["max_decrease"])
        with self.assertRaises(ValueError):
            risk_ledger(2,3,N=29)
        with self.assertRaises(ValueError):
            block_profile(range(6),[range(6),range(1,7)])


if __name__=="__main__":
    unittest.main()
