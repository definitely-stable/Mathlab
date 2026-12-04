"""Independent weighted index audit for actual original FULL/CORE books."""
from collections import defaultdict, Counter
from itertools import product, combinations
import unittest
from gio_t3c2_partial_books import make_model, selected_mask, full_core_book
from test_gio_t3f16b_mixed_corner_identity import audit as audit_theta


def audit(flags,f,g,A,C,side):
    A,C=set(A),set(C)
    assert C<=A<=set(range(len(flags)))
    theta,D=audit_theta(flags,f,g,A,C)
    if side=="line":
        flags=[(l,p) for p,l in flags]
        f,g=g,f
    RI={p for p,l in flags}
    RA={flags[i][0] for i in A}
    RC={flags[i][0] for i in C}
    byline=defaultdict(set)
    for p,l in flags:
        byline[l].add(p)
    adj={p:set() for p in RI}
    for ps in byline.values():
        for p,q in combinations(ps,2):
            adj[p].add(q)
            adj[q].add(p)
    symbols=set(x for pair in f for x in pair)
    count={(p,x):sum(x in f[q] for q in adj[p]) for p in RI for x in symbols}
    G=sum(c*c for c in count.values())
    ra,rc=defaultdict(set),defaultdict(set)
    for ids,row in ((A,ra),(C,rc)):
        for i in ids:
            p,l=flags[i]
            for y in g[l]:
                row[p,y].add(i)
    sy={y for pair in g for y in pair}
    K=max((sum(i!=j and (
        (flags[i][0]==flags[j][0] and bool(set(g[flags[i][1]])&set(g[flags[j][1]]))) or
        (flags[i][1]==flags[j][1] and bool(set(f[flags[i][0]])&set(f[flags[j][0]]))))
        for j in C) for i in C),default=0)
    d=max((sum(q==p for q,l in flags) for p in RI),default=0)
    M=2*d*(K+1)
    index={(k,j,x,p) for j in RC for k in f[j] for x in f[j] if x!=k
           for p in RA if k in f[p]}
    projected={(p,x,k) for k,j,x,p in index}
    target={(p,x,k) for p in RI for x in symbols for k in f[p]}
    assert len(projected)==len(index)
    assert projected<=target
    assert sum(count[p,x]**2 for p,x,k in target)==2*G
    F1=F2=B=sumK=0
    keys=set()
    for k,j,x,p in index:
        c=count[p,x]
        kernel=sum(len(ra[p,y])*len(rc[j,y]) for y in sy)
        assert kernel<=M
        F1+=c*c
        F2+=kernel*kernel
        sumK+=kernel
        B+=c*kernel
        for q in adj[p]:
            if x not in f[q]:
                continue
            for y in sy:
                for a,b in product(ra[p,y],rc[j,y]):
                    key=(j,x,k,p,q,a,b,y)
                    assert key not in keys
                    keys.add(key)
    assert len(keys)==B
    assert sumK==theta
    assert F1<=2*G
    assert F2<=M*theta<=M*4*len(A)*D
    assert B*B<=F1*F2<=16*d*(K+1)*len(A)*D*G
    return B,G,F1,F2,keys


class TestF16C(unittest.TestCase):
    def test_all_729_three_state_masks(self):
        flags=list(product(range(2),range(3)))
        f=[(0,1),(1,2)]
        g=[(0,1),(1,2),(0,2)]
        for states in product(range(3),repeat=6):
            A={i for i,x in enumerate(states) if x}
            C={i for i,x in enumerate(states) if x==2}
            for side in ("point","line"):
                audit(flags,f,g,A,C,side)

    def test_deleted_original_collinearity(self):
        # Both rows are original collinear through deleted source flags.
        # Neither the FULL nor CORE induced source graph has this edge.
        flags=[(0,0),(1,0),(0,1),(1,2)]
        f=[(0,1),(0,2)]
        g=[(0,1),(0,2),(0,3)]
        B,G,_,_,_=audit(flags,f,g,{2,3},{2,3},"point")
        self.assertGreater(B,0)
        self.assertEqual(G,4)
        self.assertEqual(audit(flags,f,g,{2,3},set(),"point")[0],0)

    def test_historical_geometries(self):
        for args in (("W32","lex","full"),("W32","lex","mixed"),
                     ("W33","correlated","mixed"),
                     ("switchedDoubleW32","correlated","mixed"),
                     ("dualQminus42","lex","mixed")):
            m=make_model(args[0],args[1])
            A,C=selected_mask(m,args[2])
            for side in ("point","line"):
                with self.subTest(case=args,side=side):
                    B,G,F1,F2,keys=audit(m["flags"],m["f"],m["g"],A,C,side)
                    old=full_core_book(m,A,C,side)
                    assert (B,G,F2)==(old["source_book"],old["G"],old["F2"])
                    # Historical F1 includes zero-kernel inactive rows.
                    assert F1<=old["F1"]
                    assert keys==old["book_keys"]


if __name__=="__main__":
    unittest.main()
