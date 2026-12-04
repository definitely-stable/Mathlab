"""Original named FULL/CORE book keys and projected triple recovery.

The key is allowed to overcount triples; an entire 3walk is not a key.
"""
import unittest
from itertools import product
from gio_t3c2_partial_books import make_model, selected_mask, actual_edges
from test_gio_t3f16c_mixed_book_cauchy import audit


def recover(key, flags, f, g):
    j, x, k, p, q, a, b, y = key
    assert flags[a][0] == p and flags[b][0] == j
    def other(pair, symbol):
        if symbol not in pair:
            raise ValueError("symbol absent")
        rest = set(pair) - {symbol}
        if len(rest) != 1:
            raise ValueError("not a pair")
        return rest.pop()
    return ((x,y), (k,other(g[flags[b][1]],y)),
            (other(f[q],x),other(g[flags[a][1]],y)))


def projected_triples(m,A,C,side):
    A,C=set(A),set(C)
    flags=m["flags"]
    f,g=m["f"],m["g"]
    adj,owner=actual_edges(m,C)
    _,_,_,_,keys=audit(flags,f,g,A,C,side)
    triples=set()
    used={}
    hits=0
    for u in adj:
        for v in adj[u]:
            b=owner[tuple(sorted((u,v)))]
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
                    anchors=[m["flag_to_id"].get(t) for t in ((q,l),(p,l),(p,r))]
                    if not set(anchors)<=A:
                        continue
                    if {u[0],z[0]} & set(f[p]) or {u[1],z[1]} & set(g[l]):
                        continue
                    if side=="point":
                        if v[0] not in f[p]:
                            continue
                        key=(flags[b][0],u[0],v[0],p,q,anchors[2],b,u[1])
                        triple=(u,v,z)
                        decoded=recover(key,flags,f,g)
                    else:
                        if v[1] not in g[l]:
                            continue
                        key=(flags[b][1],u[1],v[1],l,r,anchors[0],b,u[0])
                        triple=tuple(t[::-1] for t in (u,v,z))
                        decoded=recover(key,[t[::-1] for t in flags],g,f)
                    assert key in keys
                    assert decoded==triple
                    if key in used:
                        assert used[key]==triple
                    used[key]=triple
                    triples.add(triple)
                    hits+=1
    assert len(triples)<=len(used)<=len(keys)
    return hits,len(triples)


class TestNamedKeys(unittest.TestCase):
    def test_six_original_flags_full_only_anchor(self):
        # Original projection q--ell--p--r and a separate physical 3walk.
        # Only the three residual edge owners are CORE.
        flags=[(0,0),(1,0),(1,1),(2,2),(3,3),(4,4)]
        f=[(0,3),(1,4),(0,1),(1,2),(2,3)]
        g=[(4,5),(0,3),(0,1),(1,2),(2,3)]
        A=set(range(6)); C={3,4,5}
        _,_,_,_,keys=audit(flags,f,g,A,C,"point")
        key=(2,0,1,1,0,2,3,0)
        self.assertIn(key,keys)
        self.assertEqual(recover(key,flags,f,g),((0,0),(1,1),(3,3)))
        # The witness is not merely an abstract key: check the actual
        # residual edges and the three original, FULL-only projection flags.
        for a,b,owner_id in zip(((0,0),(1,1),(2,2)),((1,1),(2,2),(3,3)),(3,4,5)):
            p,l=flags[owner_id]
            self.assertEqual({a[0],b[0]},set(f[p]))
            self.assertEqual({a[1],b[1]},set(g[l]))
            self.assertIn(owner_id,C)
        self.assertEqual([flags[i] for i in (0,1,2)],[(0,0),(1,0),(1,1)])
        self.assertTrue({0,1,2}<=A-C)
        self.assertNotIn(key,audit(flags,f,g,C,C,"point")[-1])
        self.assertNotIn(key,audit(flags,f,g,A-{2},C,"point")[-1])

    def test_reconstruct_without_assuming_every_key_is_a_path(self):
        flags=list(product(range(2),range(3)))
        f=[(0,1),(1,2)]; g=[(0,1),(1,2),(0,2)]
        for states in product(range(3),repeat=6):
            A={i for i,x in enumerate(states) if x}
            C={i for i,x in enumerate(states) if x==2}
            for side in ("point","line"):
                B,_,_,_,keys=audit(flags,f,g,A,C,side)
                self.assertEqual(B,len(keys))
                F,G,fs=(f,g,flags) if side=="point" else (g,f,[t[::-1] for t in flags])
                for key in keys:
                    u,v,z=recover(key,fs,F,G)
                    self.assertNotEqual(u[0],v[0])
                    self.assertNotEqual(u[1],v[1])
                    self.assertNotEqual(u[0],z[0])
                    self.assertNotEqual(u[1],z[1])

    def test_actual_projected_threewalks(self):
        for name,labels,mask in (("W32","lex","full"),("W32","lex","mixed"),
                                 ("W33","correlated","mixed"),
                                 ("switchedDoubleW32","correlated","mixed"),
                                 ("dualQminus42","lex","mixed")):
            m=make_model(name,labels)
            A,C=selected_mask(m,mask)
            for side in ("point","line"):
                with self.subTest(case=name,side=side):
                    projected_triples(m,A,C,side)


if __name__=="__main__":
    unittest.main()
