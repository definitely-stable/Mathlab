"""F16-E1: literal first-inner walk count, middle fibres, and trace energy."""
import unittest
from collections import Counter
from itertools import combinations, product
from gio_t3c2_partial_books import make_model, selected_mask, actual_edges
from test_gio_t3f16c_mixed_book_cauchy import audit
from test_gio_t3f16d_named_book_keys import projected_triples


def energy(adj):
    vertices=set(adj)
    common={(v,z):len(set(adj[v])&set(adj[z])) for v,z in product(vertices,repeat=2)}
    D=max((len(adj[v]) for v in vertices),default=0)
    T=sum(n*n for n in common.values())
    # independent closed 4walk census
    closed=sum(1 for v in vertices for w in adj[v] for z in adj[w]
               for u in adj[z] if v in adj[u])
    assert T==closed
    return common,D,T


def verify(adj,walks,B):
    common,D,T=energy(adj)
    triples=Counter((u,v,z) for u,v,w,z in walks)
    assert len(triples)<=B
    assert all(n<=common[v,z] for (u,v,z),n in triples.items())
    E=sum(common[v,z]**2 for u,v,z in triples)
    assert len(walks)**2<=len(triples)*E
    assert E<=D*T
    assert len(walks)**2<=B*D*T
    return triples


def actual_blockers(m,A,C):
    adj,_=actual_edges(m,C)
    f,g=m["f"],m["g"]
    hits=[set() for _ in range(4)]
    for u in adj:
        for v in adj[u]:
            for w in adj[v]:
                for z in adj[w]:
                    walk=(u,v,w,z)
                    if len({s[0] for s in walk})!=4 or len({s[1] for s in walk})!=4:
                        continue
                    q=m["point_by_pair"].get(tuple(sorted((u[0],z[0]))))
                    r=m["line_by_pair"].get(tuple(sorted((u[1],z[1]))))
                    if (q,r) not in m["projection"]:
                        continue
                    p,l=m["projection"][q,r]
                    if not {m["flag_to_id"].get(t) for t in ((q,l),(p,l),(p,r))}<=set(A):
                        continue
                    if {u[0],z[0]}&set(f[p]) or {u[1],z[1]}&set(g[l]):
                        continue
                    for i,yes in enumerate((v[0] in f[p],v[1] in g[l],w[0] in f[p],w[1] in g[l])):
                        if yes:
                            hits[i].add(walk)
    return adj,hits


class TestInnerWalkMultiplicity(unittest.TestCase):
    def test_all_five_vertex_graphs(self):
        edges=list(combinations(range(5),2))
        for mask in range(1<<len(edges)):
            adj={v:set() for v in range(5)}
            for i,(v,w) in enumerate(edges):
                if mask>>i&1:
                    adj[v].add(w);adj[w].add(v)
            walks={(u,v,w,z) for u in adj for v in adj[u] for w in adj[v] for z in adj[w]}
            for W in (walks,{t for t in walks if len(set(t))==4},
                      {t for t in walks if (sum(t)+mask)%3==0},set()):
                verify(adj,W,len({(u,v,z) for u,v,w,z in W}))

    def test_strict_middle_multiplicity(self):
        adj={v:set() for v in range(5)}
        for v,w in ((0,1),(1,2),(2,4),(1,3),(3,4)):
            adj[v].add(w);adj[w].add(v)
        W={(0,1,2,4),(0,1,3,4)}
        self.assertEqual(verify(adj,W,1),Counter({(0,1,4):2}))
        self.assertGreater(len(W),1)

    def test_actual_historical_four_positions(self):
        for name,labels,mask in (("W32","lex","full"),("W32","lex","mixed"),
                                 ("W33","correlated","mixed"),
                                 ("switchedDoubleW32","correlated","mixed"),
                                 ("dualQminus42","lex","mixed"),
                                 ("W32","lex","empty_core")):
            m=make_model(name,labels)
            A,C=selected_mask(m,mask)
            adj,hits=actual_blockers(m,A,C)
            for i,side in enumerate(("point","line")):
                B=audit(m["flags"],m["f"],m["g"],A,C,side)[0]
                first=verify(adj,hits[i],B)
                self.assertEqual((len(hits[i]),len(first)),projected_triples(m,A,C,side))
                reversed_second={t[::-1] for t in hits[i+2]}
                self.assertEqual(reversed_second,hits[i])
                verify(adj,reversed_second,B)

if __name__=="__main__":
    unittest.main()
