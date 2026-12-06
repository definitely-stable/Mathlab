"""F17-C3B: exact literal centered product and source overlap transfer."""
from fractions import Fraction as F
from itertools import combinations, permutations, product
import unittest
from gio_t3d4_few_outliers import original_source_case, exact_symmetric_inertia
from gio_t3d5_positive_tail import source_adjacency, centered_cutoff_operator, witness_for_fixture
from gio_t3d7_local_psd_rowtop import row_top_local_energy, source_local_constants
from test_gio_t3f17c3a_psd_rowtop import pairings


def mm(A,B):
    n=len(A)
    return [[sum(A[i][p]*B[p][j] for p in range(n)) for j in range(n)] for i in range(n)]


def center_product(A,k,c):
    n=len(A)
    assert n>0 and all(sum(row)==k for row in A)
    assert all(A[i][j]==A[j][i] for i,j in product(range(n),repeat=2))
    P=[[F(i==j)-F(1,n) for j in range(n)] for i in range(n)]
    B=[[F(A[i][j])-c*(i==j) for j in range(n)] for i in range(n)]
    D=mm(mm(P,B),P)
    assert D==[[B[i][j]-F(k-c,n) for j in range(n)] for i in range(n)]
    assert all(sum(row)==0 for row in D)
    assert mm(P,P)==P
    assert all(A[i][j]==F(k,n)+c*P[i][j]+D[i][j]
               for i,j in product(range(n),repeat=2))
    return P,D


def verify_pairings(A,k,c,P,D,W,labels,a):
    n=len(A)
    assert exact_symmetric_inertia(W)["negative"]==0
    rem=[[W[i][j]-D[i][j] for j in range(n)] for i in range(n)]
    assert exact_symmetric_inertia(rem)["negative"]==0
    Q=pairings(A,labels); pd=pairings(D,labels); pp=pairings(P,labels)
    principal=pairings([[F(k,n) for _ in range(n)] for _ in range(n)],labels)
    B=F(row_top_local_energy(W,a)["exact_rowtop_energy"])
    assert Q==principal+c*pp+pd
    assert principal<=2*k*(a-1)
    assert pp<=2*n
    assert pd<=pairings(W,labels)<=B
    assert Q<=2*k*(a-1)+2*c*n+B
    return Q,B


class TestCenterOverlap(unittest.TestCase):
    def test_all_regular_four_vertex_graphs(self):
        edges=list(combinations(range(4),2)); count=0
        for mask in range(1<<len(edges)):
            A=[[0]*4 for _ in range(4)]
            for j,(p,q) in enumerate(edges):
                if mask>>j&1:
                    A[p][q]=A[q][p]=1
            if len(set(map(sum,A)))!=1:
                continue
            count+=1;k=sum(A[0])
            for c in (0,1,5):
                P,D=center_product(A,k,c)
                # kI dominates D, verified independently for every graph.
                W=[[F(k)*(i==j) for j in range(4)] for i in range(4)]
                for labels in permutations(list(combinations(range(4),2)),4):
                    verify_pairings(A,k,c,P,D,W,labels,4)
        self.assertGreater(count,1)
        P,D=center_product([[0]],0,3)
        self.assertEqual((P,D),([[0]],[[0]]))
        verify_pairings([[0]],0,3,P,D,[[F(0)]],[(0,1)],2)

    def test_actual_original_psd_sources(self):
        for name,ell in (("wenger3",1),("doubleW32",2),("W32",2)):
            src,maps=original_source_case(name)
            r=min(src["s"],src["t"])
            for side,key in (("point","f"),("line","g")):
                nbr=src["neighbors_point" if side=="point" else "neighbors_line"]
                labels=maps[key];a=len(set(x for pair in labels for x in pair))
                A,k=source_adjacency(nbr);P,D=center_product(A,k,ell*r)
                self.assertEqual(D,centered_cutoff_operator(nbr,ell*r))
                W=witness_for_fixture(name,src,side,ell)
                O,B=verify_pairings(A,k,ell*r,P,D,W,labels,a)
                self.assertEqual(O,2*sum(j in nbr[i] and bool(set(labels[i])&set(labels[j]))
                                         for i,j in combinations(range(len(labels)),2)))

    def test_exact_scale_and_odd_budget_ceiling(self):
        for u,k0,a0,ell,v0,M in product((1,2,7),(1,3),(2,5),(0,2),(1,4),(0,1,3)):
            r=u*u;k=k0*r*r;a=a0*r*u;c=ell*r;V=v0*r**3;B=M*r**4
            j0=k0*a0+ell*v0+(M+1)//2
            O=2*k*a+2*c*V+B
            self.assertLessEqual(O,2*j0*r**4)
            if u==1 and M%2==0:
                self.assertEqual(O,2*j0*r**4)


if __name__=="__main__":
    unittest.main()
