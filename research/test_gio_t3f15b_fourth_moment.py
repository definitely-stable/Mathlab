"""F15-B independent literal path and fourth trace audit."""
from collections import Counter, defaultdict
from itertools import combinations, product
import unittest
from gio_t3c2_partial_books import make_model, selected_mask
from test_gio_t3f15a_coordinate_returns import check_returns
from gio_t3f3_standalone_t3 import literal_proper_and_return_moments


def check_fourth(flags, f, g, core):
    core = list(core)
    adj = defaultdict(set)
    for i in core:
        p, l = flags[i]
        for x, y in product(f[p], g[l]):
            xx = next(iter(set(f[p]) - {x}))
            yy = next(iter(set(g[l]) - {y}))
            assert (xx, yy) not in adj[x, y]
            adj[x, y].add((xx, yy))
    D = max(map(len, adj.values()), default=0)
    proper, improper = Counter(), Counter()
    qx = qy = 0
    for u, ns in adj.items():
        for v in ns:
            for w in adj[v]:
                good = all(len({u[t], v[t], w[t]}) == 3 for t in (0, 1))
                (proper if good else improper)[u, w] += 1
                qx += u[0] == w[0]
                qy += u[1] == w[1]
    count = {(u,w): len(adj[u] & adj[w]) for u,w in product(adj, repeat=2)}
    for (u,w), k in count.items():
        good = u[0] != w[0] and u[1] != w[1]
        assert proper[u,w] == (k if good else 0)
        assert improper[u,w] == (0 if good else k)
        assert improper[u,w] <= D
    assert not (proper.keys() & improper.keys())
    trace4 = sum(u in adj[z] for u in adj for v in adj[u]
                 for w in adj[v] for z in adj[w])
    p2 = sum(v*v for v in proper.values())
    r2 = sum(v*v for v in improper.values())
    assert trace4 == sum(k*k for k in count.values()) == p2+r2
    assert sum(improper.values()) <= qx+qy
    assert r2 <= D*(qx+qy)
    xx, yy, j = check_returns(flags, f, g, core)
    assert (qx,qy) == (xx,yy)
    assert trace4 <= p2+D*(8*len(core)+4*j)
    return trace4,p2,r2,D,qx,qy


class TestF15B(unittest.TestCase):
    def test_all_512_incidence_subsets(self):
        labels = list(combinations(range(3),2))
        flags = list(product(range(3),repeat=2))
        for mask in range(512):
            check_fourth(flags,labels,labels,
                         [i for i in range(9) if mask & (1<<i)])

    def test_double_counted_backtrack_and_single_typed_conflict(self):
        f = [(0,1),(2,3),(0,4)]
        g = [(0,1),(2,3),(1,4)]
        flags = list(product(range(3),repeat=2))
        self.assertEqual(check_fourth(flags,f,g,[]), (0,0,0,0,0,0))
        self.assertEqual(check_fourth(flags,f,g,[0]), (4,0,4,1,4,4))
        for core in ([0,1],[0,2],[0,6],range(9)):
            check_fourth(flags,f,g,core)

    def test_actual_geometries_and_historical_f3(self):
        for args in (("W32","lex","full"),("W32","lex","mixed"),
                     ("W33","correlated","mixed"),
                     ("switchedDoubleW32","correlated","mixed"),
                     ("dualQminus42","lex","mixed")):
            with self.subTest(case=args):
                m = make_model(args[0],args[1])
                _, core = selected_mask(m,args[2])
                t,p,r,D,qx,qy = check_fourth(m["flags"],m["f"],m["g"],core)
                old = literal_proper_and_return_moments(*args)
                self.assertEqual((t,p,r,D,qx,qy),(
                    old["exact_tr_A4"],
                    old["exact_proper_P2_Frobenius_squared"],
                    old["exact_improper_R2_Frobenius_squared"],
                    old["actual_CORE_max_physical_degree"],
                    old["actual_coordinate_two_returns_x"],
                    old["actual_coordinate_two_returns_y"]))


if __name__ == "__main__":
    unittest.main()
