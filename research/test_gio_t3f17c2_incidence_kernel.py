"""F17-C2: literal original incidence second-walk caps, both types."""
from itertools import combinations, product
from collections import defaultdict
import unittest
from gio_t3c2_partial_books import make_model
from gio_t3c_intrinsic_defect import defect_matrices, exact_second_walk_identity
from test_gio_t3f17c1_gram_kernel_occupancy import check


def rows(flags):
    R=defaultdict(set); S=defaultdict(set)
    for p,l in flags:
        R[p].add(l); S[l].add(p)
    return dict(R),dict(S)


def forbidden(R):
    joins={frozenset((p,q)):R[p]&R[q] for p,q in combinations(R,2)}
    c4=any(len(v)>1 for v in joins.values())
    c6=False
    for p,q,z in combinations(R,3):
        a,b,c=(joins[frozenset(pair)] for pair in ((p,q),(q,z),(z,p)))
        if any(len({l,m,n})==3 for l,m,n in product(a,b,c)):
            c6=True
            break
    return c4,c6


def verify(R,S):
    s=max(1,max(map(len,S.values()),default=0)-1)
    t=max(1,max(map(len,R.values()),default=0)-1)
    adj={q:{p for l in R[q] for p in S[l] if p!=q} for q in R}
    for q,z in product(R,repeat=2):
        N=adj[q]&adj[z]
        if q==z:
            assert len(N)<=(t+1)*s
        elif z in adj[q]:
            l,=R[q]&R[z]
            assert N<=S[l]-{q,z}
            assert len(N)<=s-1
        else:
            joins=[next(iter(R[q]&R[p])) for p in N]
            assert len(joins)==len(set(joins))
            assert len(N)<=t+1
        assert len(N)<=(t+1)*s*(q==z)+max(0,s-t-2)*(z in adj[q])+t+1
    return adj,s,t


class TestIncidenceKernel(unittest.TestCase):
    def test_exhaustive_small_sources(self):
        accepted=0
        flags=list(product(range(3),range(4)))
        for mask in range(1<<len(flags)):
            R,S=rows(f for i,f in enumerate(flags) if mask>>i&1)
            bad=forbidden(R)
            self.assertEqual(bad,forbidden(S))
            if any(bad):
                continue
            accepted+=1
            verify(R,S);verify(S,R)
        self.assertGreater(accepted,100)

    def test_forbidden_patterns_are_material(self):
        # C4 with two distinct joins, each carrying another point.
        R,S=rows(((0,0),(1,0),(2,0),(0,1),(1,1),(3,1)))
        self.assertEqual(forbidden(R),(True,False))
        adj={q:{p for l in R[q] for p in S[l] if p!=q} for q in R}
        self.assertGreater(len(adj[0]&adj[1]),max(map(len,S.values()))-2)
        # Three different joins of a triangle: no C4, but a C6.
        R,S=rows(((0,0),(1,0),(1,1),(2,1),(2,2),(0,2)))
        self.assertEqual(forbidden(R),(False,True))
        adj={q:{p for l in R[q] for p in S[l] if p!=q} for q in R}
        self.assertEqual(len(adj[0]&adj[1]),1)
        self.assertEqual(max(map(len,S.values()))-2,0)

    def test_actual_original_sources(self):
        for name,scheme in (("W32","lex"),("W33","correlated"),
                            ("switchedDoubleW32","correlated"),("dualQminus42","lex")):
            m=make_model(name,scheme)
            R,S=rows(m["flags"])
            self.assertEqual(forbidden(R),(False,False))
            Dp,Dl,_=defect_matrices(m)
            for U,V,labels,D in ((R,S,m["f"],Dp),(S,R,m["g"],Dl)):
                adj,s,t=verify(U,V)
                self.assertEqual(set(U),set(range(len(labels))))
                ordered=[adj[q] for q in range(len(labels))]
                exact_second_walk_identity(ordered,D,s,t)
                G,O=check(U,labels,adj,s*(t+1),max(0,s-t-2),t+1)
                self.assertGreater(G,0)
                self.assertGreaterEqual(O,0)


if __name__=="__main__":
    unittest.main()
