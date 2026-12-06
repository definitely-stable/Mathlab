"""F17-C3A: literal overlap sparsity, exact finite row-top, PSD transfer."""
from itertools import combinations, permutations, product
from fractions import Fraction as F
import unittest
from gio_t3d7_local_psd_rowtop import row_top_local_energy
from gio_t3d4_few_outliers import original_source_case
from gio_t3d5_positive_tail import witness_for_fixture
from gio_t3d4_few_outliers import exact_symmetric_inertia


def pairings(W,labels):
    n=len(labels)
    X=set(x for pair in labels for x in pair)
    entry=[[len(set(labels[i])&set(labels[j])) for j in range(n)] for i in range(n)]
    a=len(X)
    assert all(entry[i][i]==2 for i in range(n))
    assert all(entry[i][j]<=1 for i in range(n) for j in range(n) if i!=j)
    assert all(sum(entry[i][j] for j in range(n) if i!=j)<=2*(a-2) for i in range(n))
    quad=sum(W[i][j] for x in X for i in range(n) for j in range(n)
             if x in labels[i] and x in labels[j])
    assert quad==sum(W[i][j]*entry[i][j] for i in range(n) for j in range(n))
    for i in range(n):
        assert sum(W[i][j]*entry[i][j] for j in range(n))==2*W[i][i]+sum(
            W[i][j] for j in range(n) if i!=j and entry[i][j])
    return quad


def subset_top(W,a):
    n=len(W); cap=min(n-1,2*(a-2))
    return 2*sum(W[i][i] for i in range(n))+sum(
        max(sum(max(0,W[i][j]) for j in S)
            for h in range(cap+1) for S in combinations([j for j in range(n) if j!=i],h))
        for i in range(n))


class TestPSDRowTop(unittest.TestCase):
    def test_signed_small_all_pair_assignments(self):
        W=[[F(2*i+1,3) if i==j else F(((i+1)*(j+1))%7-3,5)
            for j in range(4)] for i in range(4)]
        B=subset_top(W,4)
        self.assertEqual(B,F(row_top_local_energy(W,4)["exact_rowtop_energy"]))
        for labels in permutations(list(combinations(range(4),2)),4):
            self.assertLessEqual(pairings(W,labels),B)
        # Capacity zero, all negative offdiagonals, and unused rows.
        self.assertEqual(subset_top([[F(1)]],2),2)
        Wneg=[[F(1) if i==j else F(-9) for j in range(4)] for i in range(4)]
        self.assertEqual(subset_top(Wneg,4),8)

    def test_saturated_support_exact_capacity(self):
        # All unordered pairs saturate the exact row capacity, including a=2.
        # The subtraction is per symbol fibre, not once after the sum.
        for a in range(2,8):
            labels=list(combinations(range(a),2))
            n=len(labels)
            for i,pair in enumerate(labels):
                support={j for j,other in enumerate(labels)
                         if i!=j and set(pair)&set(other)}
                counts=[sum(j!=i and x in other for j,other in enumerate(labels))
                        for x in pair]
                self.assertEqual(counts,[a-2,a-2])
                self.assertEqual(len(support),sum(counts))
                self.assertEqual(len(support),2*(a-2))
            W=[[F(0) if i==j else F(1) for j in range(n)] for i in range(n)]
            self.assertEqual(pairings(W,labels),n*2*(a-2))
            self.assertEqual(F(row_top_local_energy(W,a)["exact_rowtop_energy"]),
                             n*2*(a-2))

    def test_exact_psd_dominance_with_signed_entries(self):
        W=[[F(3) if i==j else F(-1,3) for j in range(4)] for i in range(4)]
        B=subset_top(W,4)
        for v in product((-2,0,3),repeat=4):
            D=[[W[i][j]-F(v[i]*v[j],7) for j in range(4)] for i in range(4)]
            for labels in permutations(list(combinations(range(4),2)),4):
                pd=pairings(D,labels); pw=pairings(W,labels)
                correction=sum(F(sum(v[i] for i in range(4) if x in labels[i])**2,7)
                               for x in range(4))
                self.assertEqual(pw-pd,correction)
                self.assertLessEqual(pd,pw)
                self.assertLessEqual(pw,B)
        # Wrong Loewner direction is not a valid premise.
        labels=[(0,1),(1,2),(2,3),(0,3)]
        D=[[W[i][j]+1 for j in range(4)] for i in range(4)]
        self.assertGreater(pairings(D,labels),pairings(W,labels))

    def test_original_source_witnesses(self):
        for name,mode in (("wenger3",1),("doubleW32",2)):
            src,maps=original_source_case(name)
            for side,key in (("point","f"),("line","g")):
                labels=maps[key]
                W=witness_for_fixture(name,src,side,mode)
                self.assertEqual(exact_symmetric_inertia(W)["negative"],0)
                a=len(set(x for pair in labels for x in pair))
                B=F(row_top_local_energy(W,a)["exact_rowtop_energy"])
                self.assertLessEqual(pairings(W,labels),B)


if __name__=="__main__":
    unittest.main()
