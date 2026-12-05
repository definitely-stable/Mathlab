"""F16-F: exact source-to-scalar specialization on original frozen cores.

The selected moment is a separate formal input: this oracle directly
counts the proper-two energy and tests the downstream trace budget.
"""
import unittest
from fractions import Fraction as F
from itertools import product
from math import isqrt
from gio_t3c2_partial_books import make_model, selected_mask, actual_edges, original_source_conflict_degrees
from test_gio_t3f16c_mixed_book_cauchy import audit
from test_gio_t3f16e1_inner_walk_multiplicity import actual_blockers, energy


def ceil_sqrt_fraction(x):
    assert x>=0
    q=(x.numerator+x.denominator-1)//x.denominator
    t=isqrt(q)
    return t+(t*t<q)


def frozen(m,A,D,K):
    I=set(range(len(m["flags"])))
    adj,_=actual_edges(m,I)
    degrees,_,_=original_source_conflict_degrees(m,I)
    return {i for i in A if degrees[i]<=K and
            all(len(adj.get((x,y),()))<=D for x in m["f"][m["flags"][i][0]]
                for y in m["g"][m["flags"][i][1]])}


def check(m,A,C,D,K,r):
    n0=F(len(m["flags"]),r**4)
    b=max(m["s"],m["t"])
    T=F(D,r)
    adj,hits=actual_blockers(m,A,C)
    common,Delta,Q=energy(adj)
    dconf,_,eJ=original_source_conflict_degrees(m,C)
    assert Delta<=D and all(v<=K for v in dconf.values())
    J0=F(eJ,r**4)
    P2=sum(n*n for (u,z),n in common.items() if u[0]!=z[0] and u[1]!=z[1])
    # Independent proper-two partition: all physical edges flip both coordinates.
    R2=sum(n*n for (u,z),n in common.items() if u[0]==z[0] or u[1]==z[1])
    assert Q==P2+R2
    assert R2<=D*(8*len(C)+4*eJ)
    P0=F(P2,r**5)
    L4=P0+T*(8*n0+4*J0)
    assert Q<=L4*r**5
    BG=[audit(m["flags"],m["f"],m["g"],A,C,side)[:2] for side in ("point","line")]
    G0=max(ceil_sqrt_fraction(F(G*G,r**11)) for B,G in BG)
    c=16*(b+1)*(K+1)*n0*T
    BK=ceil_sqrt_fraction(c*G0)
    for i,(B,G) in enumerate(BG):
        assert B*B<=c*r**6*G
        assert B**4<=BK**4*r**23
        for j in (i,i+2):
            assert len(hits[j])**2<=B*D*Q
            assert len(hits[j])**8<=BK**4*T**4*L4**4*r**47
    N=len(set.union(*hits))
    assert N<=2*len(hits[0])+2*len(hits[1])
    # An intentionally conservative exact threshold coefficient.
    eps=F(4*ceil_sqrt_fraction(BK*T*L4))
    assert 4**8*BK**4*T**4*L4**4<=eps**8*r
    assert N<=eps*r**6
    return N


class TestSourceLow(unittest.TestCase):
    def test_frozen_original_cores(self):
        for name,labels,mask in (("W32","lex","full"),("W32","lex","mixed"),
                                 ("W33","correlated","mixed"),
                                 ("switchedDoubleW32","correlated","mixed"),
                                 ("dualQminus42","lex","mixed")):
            m=make_model(name,labels)
            A,_=selected_mask(m,mask)
            I=set(range(len(m["flags"])))
            adj,_=actual_edges(m,I)
            _,Kmax,_=original_source_conflict_degrees(m,I)
            Dmax=max(map(len,adj.values()),default=0)
            for D,K in ((Dmax,Kmax),(Dmax//2,Kmax),(Dmax,Kmax//2),(0,0)):
                with self.subTest(case=name,D=D,K=K):
                    C=frozen(m,A,D,K)
                    check(m,A,C,D,K,min(m["s"],m["t"]))

    def test_scaling_with_exact_rational_constants(self):
        # Equality in the scalar book and trace substitutions, with asymmetric degrees.
        for r,k,b,n0,T in product((1,2,7),(1,3),(1,5),(F(2,3),F(9,4)),(F(3,2),F(5,3))):
            d=(b+1)*r; N=n0*r**4; D=T*r; G=F(11,7)
            c=16*(b+1)*k*n0*T
            self.assertEqual(16*d*k*N*D*G,c*r**6*G)
            J0=F(7,3); P0=F(13,5)
            self.assertEqual(P0*r**5+D*(8*N+4*J0*r**4),
                             (P0+T*(8*n0+4*J0))*r**5)

if __name__=="__main__":
    unittest.main()
