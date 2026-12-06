"""Independent C2 checks: finite falsifiers, not an asymptotic proof."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
import unittest

from frontier_c2_codegrees import (
    checked, max_codegrees, extract_capped, hybrid_lower, degree_cap_plan,
    paired_block_example, d6_envelope, bbo_residual_envelope, role_ledger
)
from gio_generalized_gq import model


def literal_delta(edges,vertices,j):
    return max((sum(set(s)<=set(e) for e in edges)
                for s in combinations(vertices,j)),default=0)


class FrontierC2(unittest.TestCase):
    def test_exhaustive_hybrid_and_maximality(self):
        v=tuple(range(5))
        all_edges=tuple(combinations(v,3))
        for mask in range(1<<len(all_edges)):
            e=tuple(s for i,s in enumerate(all_edges) if mask>>i&1)
            M=min(sum(x not in s for s in e) for x in v)
            for caps in ({1:1},{1:2,2:1},{2:2,3:1}):
                f=extract_capped(v,e,3,caps)
                F=f["edges"]
                self.assertTrue(set(F)<=set(e))
                for j,b in caps.items():
                    self.assertLessEqual(literal_delta(F,v,j),b)
                for edge in set(e)-set(F):
                    self.assertTrue(any(literal_delta(F+(edge,),v,j)>b
                                        for j,b in caps.items()))
                if not M:
                    continue
                orders=tuple(caps)
                for a_mask in range(1<<len(orders)):
                    A=tuple(j for i,j in enumerate(orders) if a_mask>>i&1)
                    upper={j:literal_delta(e,v,j) for j in orders if j not in A}
                    bound=hybrid_lower(3,1,M,caps,A,upper)
                    self.assertGreaterEqual(len(F),bound["lower"])
                plan=degree_cap_plan(1,M,3)
                kept=extract_capped(v,e,3,{1:plan["cap"]})["edges"][:M]
                self.assertEqual(len(kept),M)
                self.assertLessEqual(literal_delta(kept,v,1),plan["cap"])

    def test_robust_regular_counterexample(self):
        for r in (2,3):
            v,e,z=paired_block_example(r)
            m,L=z["m"],z["L"]
            self.assertEqual((len(v),len(e)),(6*m,m*L))
            counts=Counter(x for edge in e for x in edge)
            self.assertEqual(set(counts.values()),{L})
            self.assertEqual(len(counts),len(v))
            self.assertGreaterEqual(z["M"],len(e)//2)
            matching=tuple(e[i*L] for i in range(m))
            self.assertEqual(len({x for edge in matching for x in edge}),len(v))
            for Z in (set(range(z["q"])),set(v[-z["q"]:]),
                      set(v[::12]) if len(v[::12])<=z["q"] else set()):
                self.assertGreaterEqual(sum(not Z.intersection(edge) for edge in e),z["M"])
            F=tuple(e[::2])
            c=max_codegrees(v,F,6)
            self.assertGreaterEqual(c[2],Q(len(F),m))
            # All positive-degree vertices have a block mate in every incident edge.
            degrees=Counter(x for edge in F for x in edge)
            pairs=Counter(s for edge in F for s in combinations(edge,2))
            local={i:0 for i in v}
            for (i,j),n in pairs.items():
                local[i]=max(local[i],n)
                local[j]=max(local[j],n)
            self.assertEqual(sum(local.values()),6*len(F))
            self.assertTrue(all(local[i]==degrees[i] for i in v))

    def test_exact_concentration_arithmetic_and_sensitivity(self):
        p=Q(5175,51**6)
        for q,M in ((0,1),(3,7),(100,1500),(999,10000)):
            x=degree_cap_plan(q,M)
            self.assertGreaterEqual(x["cap"]*(q+1),6*M)
            self.assertEqual(x["exponent_lower"],p*p*M/(12*x["cap"]))
            self.assertLessEqual(x["retain_half_budget"]*x["cap"],Q(M,2))
        # Toy independent bit coefficients only; event dependence allowed.
        e=((0,1,2),(0,2,3),(1,3,4))
        d=Counter(i for edge in e for i in edge)
        def X(bits):
            return sum(sum(bits[i] for i in edge)%2==0 for edge in e)
        for bits in product(range(2),repeat=5):
            for i in range(5):
                other=list(bits)
                other[i]^=1
                self.assertLessEqual(abs(X(bits)-X(other)),d[i])
        self.assertLessEqual(sum(n*n for n in d.values()),3*max(d.values())*len(e))

    def test_actual_roles_and_source_ids(self):
        for kind,scheme in (("W32","lex"),("W32","correlated"),("W34","correlated")):
            g=model(kind,scheme)
            A=set(range(len(g["flags"])))
            if kind=="W34":
                A={i for i in A if i%3==0}
            C=set(A) if kind=="W32" else {i for i in A if i%2==0}
            x=role_ledger(g,A,C)
            for j in range(1,7):
                self.assertLessEqual(x["d6_max"][j],d6_envelope(j,x["d"]))
            for j in range(1,4):
                self.assertLessEqual(x["bbo_residual_max"][j],bbo_residual_envelope(j,x["d"]))
            # Independent role census from returned original IDs.
            role=Counter()
            for ids,res,anchors in x["role_rows"]:
                self.assertEqual(set(ids),set(res)|set(anchors))
                self.assertFalse(set(res)&set(anchors))
                self.assertTrue(set(res)<=C and set(anchors)<=A)
                for j in range(4):
                    for k in range(4):
                        if j+k:
                            for a in combinations(res,j):
                                for b in combinations(anchors,k):
                                    role[(j,k,a,b)]+=1
            for key,number in x["bbo_mixed_max"].items():
                self.assertEqual(number,max(n for rk,n in role.items() if rk[:2]==key))
            edges=x["d6"]+x["bbo"]
            self.assertTrue(all(set(e)<=A for e in edges))
            if edges:
                cap=2
                F=extract_capped(x["vertices"],edges,6,{1:cap})["edges"]
                self.assertTrue(set(F)<=set(edges))
                self.assertLessEqual(max(Counter(i for e in F for i in e).values(),default=0),cap)

    def test_fail_closed(self):
        for e in (((0,1,1),),((0,1,4),),((0,1,2),(2,1,0)),((True,1,2),)):
            with self.assertRaises(ValueError):
                checked(range(4),e,3)
        for caps in ({},{1:0},{4:1},{True:1}):
            with self.assertRaises(ValueError):
                extract_capped(range(3),[(0,1,2)],3,caps)
        with self.assertRaises(ValueError):
            hybrid_lower(6,1,1,{1:2},(),{})
        with self.assertRaises(ValueError):
            degree_cap_plan(1,1,p=0.5)
        with self.assertRaises(ValueError):
            d6_envelope(0,2)
        with self.assertRaises(ValueError):
            bbo_residual_envelope(4,2)


if __name__=="__main__":
    unittest.main()
