"""Independent literal F15-A return-set falsifiers; no selector or GQ assumption."""
from collections import Counter, defaultdict
from itertools import combinations, product
import unittest

from gio_t3c2_partial_books import make_model, selected_mask
from gio_t3f3_standalone_t3 import literal_proper_and_return_moments


def check_returns(flags, f, g, core):
    """Compare actual tagged triples with independent original-owner fibers."""
    core = sorted(core)
    assert len(set(flags)) == len(flags)
    assert len({frozenset(x) for x in f.values()}) == len(f) if isinstance(f, dict) else len({frozenset(x) for x in f}) == len(f)
    assert len({frozenset(x) for x in g.values()}) == len(g) if isinstance(g, dict) else len({frozenset(x) for x in g}) == len(g)
    adj = defaultdict(dict)
    for i in core:
        p, l = flags[i]
        x, xx = f[p]
        y, yy = g[l]
        assert x != xx and y != yy
        for u, v in (((x, y), (xx, yy)), ((x, yy), (xx, y))):
            assert v not in adj[u] and u not in adj[v]
            adj[u][v] = i
            adj[v][u] = i
    observed = set()
    for v, neighbors in adj.items():
        for u, i in neighbors.items():
            for w, j in neighbors.items():
                for side in (0, 1):
                    if u[side] == w[side]:
                        observed.add((side, i, j, u, v, w))

    # Source-first: common middle corner, then recover opposite
    # corners from pair differences; never read observed graph.
    expected = set()
    conflicts = set()
    per_pair = Counter()
    for i, j in product(core, repeat=2):
        p, l = flags[i]
        q, k = flags[j]
        fx, gx = set(f[p]), set(g[l])
        fy, gy = set(f[q]), set(g[k])
        if i != j and ((p == q and gx & gy) or (l == k and fx & fy)):
            conflicts.add(tuple(sorted((i, j))))
        for side, same in ((0, p == q), (1, l == k)):
            if not same:
                continue
            for x, y in product(fx & fy, gx & gy):
                u = (next(iter(fx - {x})), next(iter(gx - {y})))
                w = (next(iter(fy - {x})), next(iter(gy - {y})))
                expected.add((side, i, j, u, (x, y), w))
                per_pair[i, j] += 1
        want = 8 if i == j else 2 if tuple(sorted((i,j))) in conflicts else 0
        assert per_pair[i, j] == want, (i, j, per_pair[i,j], want)
    assert observed == expected, (observed - expected, expected - observed)
    qx = sum(row[0] == 0 for row in observed)
    qy = len(observed) - qx
    assert qx + qy == 8 * len(core) + 4 * len(conflicts)
    return qx, qy, len(conflicts)


class TestF15A(unittest.TestCase):
    def test_exhaustive_512_source_subsets(self):
        # All three pair labels of three symbols, all subsets of 3x3
        # incidence flags. Includes non-GQ, triangles and empty CORE.
        labels = list(combinations(range(3), 2))
        flags = list(product(range(3), repeat=2))
        for mask in range(512):
            check_returns(flags, labels, labels,
                          [i for i in range(9) if mask & (1 << i)])

    def test_pairwise_disjoint_and_shared_labels(self):
        f = [(0, 1), (2, 3), (0, 4)]
        g = [(0, 1), (2, 3), (1, 4)]
        flags = list(product(range(3), repeat=2))
        check_returns(flags, f, g, range(9))
        # One owner gives 4+4; separate same-point disjoint line labels
        # produce no conflicts; one shared symbol gives one conflict.
        self.assertEqual(check_returns(flags, f, g, [0]), (4, 4, 0))
        self.assertEqual(check_returns(flags, f, g, [0, 1]), (8, 8, 0))
        self.assertEqual(check_returns(flags, f, g, [0, 2]), (12, 8, 1))
        self.assertEqual(check_returns(flags, f, g, [0, 6]), (8, 12, 1))

    def test_real_and_non_gq_historical_counts(self):
        for args in (("W32","lex","full"), ("W32","lex","mixed"),
                     ("W33","correlated","mixed"),
                     ("switchedDoubleW32","correlated","mixed"),
                     ("dualQminus42","lex","mixed")):
            name, scheme, mask = args
            with self.subTest(case=args):
                m = make_model(name, scheme)
                _, core = selected_mask(m, mask)
                qx, qy, j = check_returns(m["flags"], m["f"], m["g"], core)
                old = literal_proper_and_return_moments(*args)
                self.assertEqual((qx,qy,j),
                    (old["actual_coordinate_two_returns_x"],
                     old["actual_coordinate_two_returns_y"],
                     old["actual_CORE_J_edges"]))

    def test_empty_core_real_geometry(self):
        m = make_model("W32", "lex")
        self.assertEqual(check_returns(m["flags"],m["f"],m["g"],[]), (0,0,0))


if __name__ == "__main__":
    unittest.main()
