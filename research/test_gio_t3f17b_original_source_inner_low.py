"""F17-B: original conflict cap, actual frozen LOW and exact threshold."""
from fractions import Fraction as F
from itertools import combinations, product
import unittest
from gio_t3c2_partial_books import (make_model, selected_mask, actual_edges,
                                   original_source_conflict_degrees, physical_d6)
from test_gio_t3f16c_mixed_book_cauchy import audit
from test_gio_t3f16e1_inner_walk_multiplicity import actual_blockers, energy
from test_gio_t3f16f_frozen_source_low import frozen, ceil_sqrt_fraction


def conflict_pairs(m, ids):
    fs,f,g=m["flags"],m["f"],m["g"]
    return {(i,j) for i,j in combinations(sorted(ids),2)
            if (fs[i][0]==fs[j][0] and set(g[fs[i][1]])&set(g[fs[j][1]]))
            or (fs[i][1]==fs[j][1] and set(f[fs[i][0]])&set(f[fs[j][0]]))}


def check_original_cap(m,A,C):
    I=set(range(len(m["flags"])))
    assert C<=A<=I
    eI,eA,eC=(conflict_pairs(m,S) for S in (I,A,C))
    assert eC<=eA<=eI
    for S,e in ((I,eI),(A,eA),(C,eC)):
        degrees,_,edge_count=original_source_conflict_degrees(m,S)
        assert edge_count==len(e)
        assert sum(degrees.values())==2*len(e)
    return len(eI),len(eC)


def check_loss(m,A,C,D,K,r,S6):
    JI,JC=check_original_cap(m,A,C)
    n0=F(len(m["flags"]),r**4)
    J0=F(JI,r**4)
    T=F(D,r)
    b=max(m["s"],m["t"])
    assert S6<=r**6
    L6=1+36*n0*T*T
    E4=ceil_sqrt_fraction(n0*L6)
    q2=16*(K+1)**2
    L4=q2*q2*E4+T*(8*n0+4*J0)
    adj,hits=actual_blockers(m,A,C)
    common,Delta,Q=energy(adj)
    assert Delta<=D
    P2=sum(n*n for (u,z),n in common.items() if u[0]!=z[0] and u[1]!=z[1])
    assert P2<=q2*q2*E4*r**5
    assert Q<=P2+D*(8*len(C)+4*JC)<=L4*r**5
    BG=[audit(m["flags"],m["f"],m["g"],A,C,side)[:2] for side in ("point","line")]
    G0=max(ceil_sqrt_fraction(F(G*G,r**11)) for B,G in BG)
    BK=ceil_sqrt_fraction(16*(b+1)*(K+1)*n0*T*G0)
    for i,(B,G) in enumerate(BG):
        assert B**4<=BK**4*r**23
        assert len(hits[i])**8<=BK**4*T**4*L4**4*r**47
    U=4*ceil_sqrt_fraction(BK*T*L4)
    # eps=U and r0=1 are a finite-fixture gate, not the F3 asymptotic choice.
    eps=F(U); r0=1
    assert 16*BK*T*L4<=U**2
    assert U**8<=eps**8*r0<=eps**8*r
    assert 4**8*BK**4*T**4*L4**4<=eps**8*r
    N=len(set.union(*hits))
    assert N<=eps*r**6
    return N


class TestSourceIntegration(unittest.TestCase):
    def test_all_ternary_owner_masks(self):
        m={"flags":list(product(range(2),range(3))),
           "f":[(0,1),(1,2)],"g":[(0,1),(1,2),(0,2)]}
        strict=0
        for states in product(range(3),repeat=6):
            A={i for i,x in enumerate(states) if x}
            C={i for i,x in enumerate(states) if x==2}
            JI,JC=check_original_cap(m,A,C)
            strict+=JC<JI
        self.assertGreater(strict,0)

    def test_frozen_original_loss(self):
        # Actual source sixsets from the existing physical rainbow DFS.
        # This is an executable oracle, not the missing formal historical bridge.
        nonzero=0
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
            S6=len(physical_d6(m,A))
            r=max(1,min(m["s"],m["t"]))
            while S6>r**6:
                r+=1
            for D,K in ((Dmax,Kmax),(Dmax//2,Kmax),(Dmax,Kmax//2),(0,0)):
                C=frozen(m,A,D,K)
                nonzero+=check_loss(m,A,C,D,K,r,S6)
        self.assertGreater(nonzero,0)

    def test_threshold_exact_boundary(self):
        for BK,T,L4 in ((F(1),F(1),F(1)),(F(4),F(9),F(16)),
                         (F(7,3),F(5,2),F(11,7)),(F(0),F(2),F(3))):
            U=4*ceil_sqrt_fraction(BK*T*L4)
            eps=F(1,8)
            threshold=(F(U)/eps)**8
            for r in (threshold,threshold+1,threshold*2):
                assert 16*BK*T*L4<=U**2
                assert U**8<=eps**8*r
                assert 4**8*BK**4*T**4*L4**4<=eps**8*r
            if BK*T*L4 and (U//4)**2==BK*T*L4:
                assert 4**8*BK**4*T**4*L4**4>eps**8*(threshold-1)


if __name__=="__main__":
    unittest.main()
