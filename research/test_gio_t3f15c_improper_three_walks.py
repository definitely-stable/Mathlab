"""Independent finite falsifiers for the F15-C fibre energy and literal walks."""
from collections import Counter, defaultdict
from itertools import combinations, product
import unittest
from gio_t3c2_partial_books import make_model, selected_mask
from gio_t3f3_standalone_t3 import literal_proper_and_return_moments
from test_gio_t3f15a_coordinate_returns import check_returns


def audit_graph(adj, tag):
    """Literal directed walks vs independent fibre-degree energy."""
    D = max(map(len, adj.values()), default=0)
    q2 = sum(tag(u) == tag(w) for v in adj for u in adj[v] for w in adj[v])
    gaps = [0, 0, 0]
    for u in adj:
        for v in adj[u]:
            for w in adj[v]:
                for z in adj[w]:
                    gaps[0] += tag(u) == tag(w)
                    gaps[1] += tag(v) == tag(z)
                    gaps[2] += tag(u) == tag(z)
    a = {v: Counter(tag(u) for u in ns) for v, ns in adj.items()}
    fibre2 = sum(n*n for row in a.values() for n in row.values())
    fibre3 = sum(sum(n*a[w][k] for k,n in a[v].items())
                 for v in adj for w in adj[v])
    assert q2 == fibre2
    assert gaps[2] == fibre3
    assert gaps[0] == gaps[1]
    assert all(n <= D*q2 for n in gaps)
    # Exact energy slack, independent of walk enumeration.
    assert sum(len(adj[v])*sum(n*n for n in a[v].values()) for v in adj) - fibre3 == (
        sum(sum((a[v][k]-a[w][k])**2 for k in a[v].keys()|a[w].keys())
            for v in adj for w in adj[v]) // 2)
    return q2, gaps


def audit_core(flags, f, g, core):
    core = list(core)
    adj = defaultdict(set)
    for i in core:
        p,l = flags[i]
        for x,y in product(f[p],g[l]):
            xx = next(iter(set(f[p])-{x}))
            yy = next(iter(set(g[l])-{y}))
            assert (xx,yy) not in adj[x,y]
            adj[x,y].add((xx,yy))
    D = max(map(len,adj.values()),default=0)
    qx,gx = audit_graph(adj,lambda v:v[0])
    qy,gy = audit_graph(adj,lambda v:v[1])
    literal = set()
    union = set()
    proper = all3 = 0
    for u in adj:
        for v in adj[u]:
            for w in adj[v]:
                for z in adj[w]:
                    path = (u,v,w,z)
                    all3 += 1
                    good = all(len({p[t] for p in path})==4 for t in (0,1))
                    proper += good
                    if not good:
                        literal.add(path)
                    if any(path[i][t]==path[j][t] for t in (0,1)
                           for i,j in ((0,2),(1,3),(0,3))):
                        union.add(path)
    assert literal == union
    assert len(literal) == all3-proper <= sum(gx)+sum(gy) <= 3*D*(qx+qy)
    xx,yy,J = check_returns(flags,f,g,core)
    assert (qx,qy)==(xx,yy)
    assert len(literal)<=3*D*(8*len(core)+4*J)
    return all3,proper,len(literal),D,qx,qy


class TestF15C(unittest.TestCase):
    def test_generic_all_1024_graphs_and_32_binary_tags(self):
        # Includes nonbipartite graphs, isolated vertices, constant tags,
        # and empty graphs. No source-coordinate hypotheses for energy.
        edges = list(combinations(range(5),2))
        for mask in range(1<<len(edges)):
            adj = {v:set() for v in range(5)}
            for i,(u,v) in enumerate(edges):
                if mask&(1<<i):
                    adj[u].add(v)
                    adj[v].add(u)
            for tagmask in range(32):
                audit_graph(adj,lambda v: (tagmask>>v)&1)

    def test_all_512_source_subsets(self):
        labels = list(combinations(range(3),2))
        flags = list(product(range(3),repeat=2))
        for mask in range(512):
            audit_core(flags,labels,labels,[i for i in range(9) if mask&(1<<i)])

    def test_historical_geometries(self):
        for args in (("W32","lex","full"),("W32","lex","mixed"),
                     ("W33","correlated","mixed"),
                     ("switchedDoubleW32","correlated","mixed"),
                     ("dualQminus42","lex","mixed")):
            with self.subTest(case=args):
                m = make_model(args[0],args[1])
                _,core = selected_mask(m,args[2])
                actual = audit_core(m["flags"],m["f"],m["g"],core)
                old = literal_proper_and_return_moments(*args)
                self.assertEqual(actual,tuple(old[k] for k in (
                    "actual_ordered_threewalks","actual_PROPER_ordered_threewalks",
                    "actual_improper_threewalks","actual_CORE_max_physical_degree",
                    "actual_coordinate_two_returns_x","actual_coordinate_two_returns_y")))

    def test_triangle_gap03_and_backtrack(self):
        # Triangle in BOTH coordinates gives pure gap-three witnesses.
        labels = [(0,1),(1,2),(0,2)]
        flags = [(0,0),(1,1),(2,2)]
        result = audit_core(flags,labels,labels,range(3))
        self.assertGreater(result[2],0)
        self.assertEqual(audit_core(flags,labels,labels,[]),(0,0,0,0,0,0))
        self.assertEqual(audit_core(flags,labels,labels,[0]),(4,0,4,1,4,4))


if __name__ == "__main__":
    unittest.main()
