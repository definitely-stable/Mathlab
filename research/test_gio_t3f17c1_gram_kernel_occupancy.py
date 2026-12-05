"""F17-C1: literal Gram kernel and occupancy, original geometry controls."""
import unittest
from itertools import combinations, permutations, product
from fractions import Fraction as F
from collections import defaultdict
from gio_t3c2_partial_books import make_model
from gio_t3c_intrinsic_defect import defect_matrices, typed_conflicts_and_gram
from test_gio_t3f16c_mixed_book_cauchy import audit


def check(rows, labels, adj, k, theta, mu):
    R=set(rows)
    X=set(x for q in R for x in labels[q])
    fibers={x:{q for q in R if x in labels[q]} for x in X}
    K={(q,z):sum(q in adj[p] and z in adj[p] for p in R) for q,z in product(R,repeat=2)}
    G=sum(len(adj[p]&S)**2 for p in R for S in fibers.values())
    expanded=sum(K[q,z] for S in fibers.values() for q,z in product(S,repeat=2))
    assert G==expanded
    assert sum(map(len,fibers.values()))==2*len(R)
    assert all(len(S)<=len(X)-1 for S in fibers.values())
    O=sum(z in adj[q] for S in fibers.values() for q,z in product(S,repeat=2))
    assert all(v<=k*(q==z)+theta*(z in adj[q])+mu for (q,z),v in K.items())
    assert G<=2*len(R)*k+theta*O+mu*sum(len(S)**2 for S in fibers.values())
    assert G<=2*len(R)*k+theta*O+2*mu*len(R)*len(X)
    return G,O


class TestGramKernel(unittest.TestCase):
    def test_all_four_vertex_graphs_and_pair_maps(self):
        R=set(range(4)); pairs=list(combinations(range(4),2)); edges=list(combinations(R,2))
        for mask in range(1<<len(edges)):
            adj={p:set() for p in R}
            for i,(p,q) in enumerate(edges):
                if mask>>i&1:
                    adj[p].add(q);adj[q].add(p)
            k=max(map(len,adj.values()))
            mu=max((len(adj[p]&adj[q]) for p,q in edges if q not in adj[p]),default=0)
            theta=max(0,max((len(adj[p]&adj[q])-mu for p,q in edges if q in adj[p]),default=0))
            for labels in permutations(pairs,4):
                check(R,labels,adj,k,theta,mu)

    def test_original_typed_geometry(self):
        for name,scheme in (("W32","lex"),("W33","correlated"),
                            ("switchedDoubleW32","correlated"),("dualQminus42","lex")):
            m=make_model(name,scheme)
            Dp,Dl,_=defect_matrices(m)
            I=set(range(len(m["flags"])))
            for side,labels,adj,D,s,t in (
                ("point",m["f"],m["neighbors_point"],Dp,m["s"],m["t"]),
                ("line",m["g"],m["neighbors_line"],Dl,m["t"],m["s"])):
                k=s*(t+1);mu=t+1;theta=max(0,s-t-2)
                G,O=check(range(len(labels)),labels,adj,k,theta,mu)
                historic=typed_conflicts_and_gram(m,labels,adj,D,s,t)
                assert G==historic["gram"]==audit(m["flags"],m["f"],m["g"],I,I,side)[1]
                assert O==2*historic["e_col"]

    def test_exact_scaling(self):
        for u,v0,k0,t0,j0,b,a0 in product((1,2,7),(1,3),(2,5),(1,4),(0,3),(1,2),(2,6)):
            r=u*u;V=v0*r**3;k=k0*r**2;theta=t0*r;O=2*j0*r**4
            mu=(b+1)*r;a=a0*r*u
            G=2*V*k+theta*O+2*mu*V*a
            G0=2*v0*k0+2*t0*j0+2*(b+1)*v0*a0
            assert G<=G0*r**5*u
            assert G*G<=G0*G0*r**11
            if u==1:
                assert G*G==G0*G0*r**11


if __name__=="__main__":
    unittest.main()
