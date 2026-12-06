"""F17-C4: exact regular source collinearity and full typed Gram budgets."""
from fractions import Fraction as F
from itertools import product, combinations
import unittest
from gio_t3d4_few_outliers import original_source_case
from gio_t3d5_positive_tail import source_adjacency, witness_for_fixture
from gio_t3d7_local_psd_rowtop import source_local_constants, row_top_local_energy
from test_gio_t3f17c2_incidence_kernel import rows, forbidden
from test_gio_t3f17c3b_centered_overlap import center_product, verify_pairings
from test_gio_t3f17c1_gram_kernel_occupancy import check


def exact_neighbors(R,S,s,t):
    assert all(len(ls)==t+1 for ls in R.values())
    assert all(len(ps)==s+1 for ps in S.values())
    adj={}
    for q,ls in R.items():
        parts=[S[l]-{q} for l in ls]
        assert all(len(part)==s for part in parts)
        assert all(not a&b for a,b in combinations(parts,2))
        adj[q]=set().union(*parts)
        assert len(adj[q])==s*(t+1)
    return adj


class TestTypedBudgets(unittest.TestCase):
    def test_all_small_biregular_c4_free(self):
        flags=list(product(range(3),range(4)))
        count=0
        for mask in range(1,1<<len(flags)):
            R,S=rows(f for i,f in enumerate(flags) if mask>>i&1)
            if forbidden(R)[0] or len(set(map(len,R.values())))!=1 or len(set(map(len,S.values())))!=1:
                continue
            s=len(next(iter(S.values())))-1;t=len(next(iter(R.values())))-1
            exact_neighbors(R,S,s,t);exact_neighbors(S,R,t,s);count+=1
        self.assertGreater(count,10)
        # Repeated joins in K2,2 violate the exact degree even though the
        # incidence graph itself is simple and exactly biregular.
        R,S=rows(product(range(2),repeat=2))
        self.assertTrue(forbidden(R)[0])
        with self.assertRaises(AssertionError):
            exact_neighbors(R,S,1,1)

    def test_original_two_typed_budgets(self):
        for name,ell in (("W32",2),("doubleW32",2),("wenger3",1)):
            for scheme in ("lex","correlated"):
                src,maps=original_source_case(name,scheme)
                s,t=src["s"],src["t"];r=min(s,t)
                b=(max(s,t)+r-1)//r
                R,S=rows(src["flags"])
                self.assertEqual(forbidden(R),(False,False))
                C=max(0,(len(S)-(t+1)*(s*t+1)+r*r-1)//(r*r))
                data=[]
                for U,V,ss,tt,side,key in ((R,S,s,t,"point","f"),(S,R,t,s,"line","g")):
                    adj=exact_neighbors(U,V,ss,tt)
                    labels=maps[key];a=len(set(x for pair in labels for x in pair))
                    nbr=[adj[q] for q in range(len(labels))]
                    self.assertEqual(nbr,src["neighbors_"+side])
                    A,k=source_adjacency(nbr);P,D=center_product(A,k,ell*r)
                    W=witness_for_fixture(name,src,side,ell)
                    O,B=verify_pairings(A,k,ell*r,P,D,W,labels,a)
                    G,O2=check(U,labels,adj,k,max(0,ss-tt-2),tt+1)
                    self.assertEqual(O,O2)
                    data.append((len(U),a,k,G,O,B))
                # This finite regression chooses a sufficient M for the
                # fixture only, NOT a new all-order fixed-M family claim.
                M=max((int(B//r**4)+(B%r**4!=0) for _,_,_,_,_,B in data))
                constants=source_local_constants(b,C,ell,M)
                v0=constants["source_V0"];a0=constants["alphabet_a0"]
                j0=constants["each_collinearity_conflict_j0"];G0=constants["original_pencil_Gram_G0"]
                for n,a,k,G,O,B in data:
                    self.assertLessEqual(n,v0*r**3)
                    self.assertLessEqual(a*a,a0*a0*r**3)
                    self.assertLessEqual(B,M*r**4)
                    self.assertLessEqual(O,2*j0*r**4)
                    self.assertLessEqual(G*G,G0*G0*r**11)

    def test_asymmetric_degree_scalars(self):
        for r,b,s,t in product((1,2,7),(1,2,5),(1,3,7),(1,4,9)):
            if max(s,t)>b*r:
                continue
            for ss,tt in ((s,t),(t,s)):
                self.assertLessEqual(ss*(tt+1),b*(b+1)*r*r)
                self.assertLessEqual(max(0,ss-tt-2),(b+2)*r)
                self.assertLessEqual(tt+1,(b+1)*r)


if __name__=="__main__":
    unittest.main()
