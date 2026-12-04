"""Independent literal mixed corner and oriented book-index checks."""
from collections import Counter, defaultdict
from itertools import product
import unittest
from gio_t3c2_partial_books import make_model, selected_mask, full_core_book


def audit(flags,f,g,A,C):
    A,C=set(A),set(C)
    assert C<=A
    assert len(set(map(frozenset,f)))==len(f)
    assert len(set(map(frozenset,g)))==len(g)
    def host(S):
        owners=defaultdict(set)
        adj=defaultdict(set)
        for i in S:
            p,l=flags[i]
            for x,y in product(f[p],g[l]):
                owners[x,y].add(i)
            x,x1=f[p]
            y,y1=g[l]
            for u,v in (((x,y),(x1,y1)),((x,y1),(x1,y))):
                assert v not in adj[u]
                adj[u].add(v)
                adj[v].add(u)
        assert set(owners)==set(adj)
        for z,ids in owners.items():
            opposite={i:(next(iter(set(f[flags[i][0]])-{z[0]})),
                         next(iter(set(g[flags[i][1]])-{z[1]}))) for i in ids}
            assert len(set(opposite.values()))==len(ids)
            assert set(opposite.values())==adj[z]
        assert sum(map(len,adj.values()))==4*len(S)
        return owners,adj
    OA,HA=host(A)
    OC,HC=host(C)
    theta=sum(len(HA[z])*len(HC[z]) for z in HA.keys()&HC.keys())
    literal={(a,c,z) for z in OA.keys()&OC.keys() for a in OA[z] for c in OC[z]}
    assert theta==len(literal)
    D=max(map(len,HC.values()),default=0)
    assert theta<=4*len(A)*D
    for side in (0,1):
        labels,other=(f,g) if side==0 else (g,f)
        ra,rc=defaultdict(set),defaultdict(set)
        for ids,rows in ((A,ra),(C,rc)):
            for i in ids:
                p,l=flags[i][side],flags[i][1-side]
                for y in other[l]:
                    rows[p,y].add(i)
        rowsA={p for p,y in ra}
        rowsC={j for j,y in rc}
        symbols={y for p,y in ra}|{y for j,y in rc}
        keys=set()
        sumK=0
        for j in rowsC:
            for k in labels[j]:
                x=next(iter(set(labels[j])-{k}))
                for p in rowsA:
                    if k not in labels[p]:
                        continue
                    sumK+=sum(len(ra[p,y])*len(rc[j,y]) for y in symbols)
                    for y in symbols:
                        for a,c in product(ra[p,y],rc[j,y]):
                            key=(j,x,k,p,a,c,y)
                            assert key not in keys
                            keys.add(key)
        image={(a,c,(k,y) if side==0 else (y,k)) for j,x,k,p,a,c,y in keys}
        assert len(keys)==sumK==theta
        assert len(image)==len(keys)
        assert image==literal
    return theta,D


class TestF16B(unittest.TestCase):
    def test_all_729_three_state_masks(self):
        flags=list(product(range(2),range(3)))
        f=[(0,1),(1,2)]
        g=[(0,1),(1,2),(0,2)]
        for states in product(range(3),repeat=6):
            A={i for i,x in enumerate(states) if x}
            C={i for i,x in enumerate(states) if x==2}
            audit(flags,f,g,A,C)

    def test_full_only_and_empty(self):
        flags=[(0,0),(0,1)]
        f=[(0,1)]
        g=[(0,1),(1,2)]
        self.assertEqual(audit(flags,f,g,{0,1},{0}),(6,1))
        self.assertEqual(audit(flags,f,g,{0},{0}),(4,1))
        self.assertEqual(audit(flags,f,g,{0,1},set()),(0,0))

    def test_historical_geometries(self):
        for args in (("W32","lex","full"),("W32","lex","mixed"),
                     ("W33","correlated","mixed"),
                     ("switchedDoubleW32","correlated","mixed"),
                     ("dualQminus42","lex","mixed")):
            m=make_model(args[0],args[1])
            A,C=selected_mask(m,args[2])
            theta,D=audit(m["flags"],m["f"],m["g"],A,C)
            for side in ("point","line"):
                with self.subTest(case=args,side=side):
                    old=full_core_book(m,A,C,side)
                    self.assertEqual(theta,old["source_full_core_theta"])
                    self.assertEqual(D,old["physical_max_degree_core"])


if __name__=="__main__":
    unittest.main()
