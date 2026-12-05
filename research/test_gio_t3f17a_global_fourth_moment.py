"""F17-A: global mixture of actual graph moments; no outcome independence."""
from fractions import Fraction as F
from itertools import combinations, permutations, product
import unittest


def traces(edges):
    adj={}
    for u,v in edges:
        adj.setdefault(u,set()).add(v)
        adj.setdefault(v,set()).add(u)
    V=list(adj)
    M2=sum(len(adj[u]) for u in V)
    M4=M6=0
    for u in V:
        two={v:len(adj[u]&adj[v]) for v in V}
        M4+=sum(n*n for n in two.values())
        M6+=sum(sum(two[w] for w in adj[v])**2 for v in V)
    assert M4*M4<=M2*M6
    return M2,M4,M6


def mixture(outcomes):
    total=[F(0)]*3
    mass=F(0)
    for w,edges in outcomes:
        mass+=w
        for i,v in enumerate(traces(edges)):
            total[i]+=w*v
    assert mass==1
    a,b,c=total
    assert b*b<=a*c
    return a,b,c


def cut_graph(flags,f,g,winners,bx,by):
    E=set()
    for i in winners:
        p,l=flags[i]
        x,z=f[p]; y,w=g[l]
        if bx[x]==bx[z] or by[y]==by[w]:
            continue
        E.add(tuple(sorted(((x,y),(z,w)))))
        E.add(tuple(sorted(((x,w),(z,y)))))
    return E


class TestGlobalFourth(unittest.TestCase):
    def test_graph_mixtures_and_zero(self):
        edges=list(combinations(range(5),2))
        allgraphs=[{e for i,e in enumerate(edges) if mask>>i&1}
                   for mask in range(1<<len(edges))]
        self.assertEqual(mixture([(F(1),set())]),(0,0,0))
        mixture((F(1,len(allgraphs)),e) for e in allgraphs)
        for i,E in enumerate(allgraphs):
            mixture([(F(2,7),E),(F(3,7),allgraphs[-1-i]),(F(2,7),set())])
        # The invalid shortcut E[b²] <= E[a]E[c] fails even for
        # empty graph / single edge, but the desired inequality is exact.
        a,b,c=mixture([(F(1,2),set()),(F(1,2),{(0,1)})])
        self.assertEqual(b*b,a*c)
        self.assertGreater(F(1,2)*traces({(0,1)})[1]**2,a*c)

    def test_global_conflicting_owners(self):
        flags=[(0,0),(0,1),(1,1)]
        f=[(0,1),(1,2)]; g=[(0,1),(1,2)]
        conflicts=[{1},{0,2},{1}]
        outcomes=[]
        for order in permutations(range(3)):
            pos={i:j for j,i in enumerate(order)}
            winners=[i for i in range(3) if all(pos[i]<pos[j] for j in conflicts[i])]
            for bx in product((0,1),repeat=3):
                for by in product((0,1),repeat=3):
                    outcomes.append((F(1,6*64),cut_graph(flags,f,g,winners,bx,by)))
        a,b,c=mixture(outcomes)
        W=sum((F(1,1+len(J)) for J in conflicts),F(0))
        self.assertEqual(a,W)
        self.assertLessEqual(a,3)
        # Three owners cannot form a proper six-owner cycle.
        D=max(max((sum(u in e for e in E) for u in {v for e in E for v in e}),default=0)
              for _,E in outcomes)
        self.assertLessEqual(c,36*D*D*W)

    def test_one_literal_six_owner_cycle(self):
        flags=[(i,i) for i in range(6)]
        f=[(i,(i+1)%6) for i in range(6)]
        g=f[:]
        outcomes=[]
        for bx in product((0,1),repeat=6):
            for by in product((0,1),repeat=6):
                outcomes.append((F(1,4096),cut_graph(flags,f,g,range(6),bx,by)))
        a,b,c=mixture(outcomes)
        self.assertEqual(a,6)
        D=2
        # One proper source sixset; all six owner cuts survive
        # in exactly four shared global assignments.
        self.assertEqual(sum(w for w,E in outcomes if len(E)==12),F(1,1024))
        self.assertLessEqual(c,F(3,128)+36*D*D*6)
        r=2; n0=F(6,r**4); T=F(D,r); L6=1+36*n0*T*T
        self.assertLessEqual(c,L6*r**6)
        self.assertLessEqual(b*b,n0*L6*r**10)


if __name__=="__main__":
    unittest.main()
