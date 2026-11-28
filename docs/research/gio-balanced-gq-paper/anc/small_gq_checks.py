"""Checks of the definitions on small generalized quadrangles (Appendix A).

The script builds the symplectic quadrangles W(2) and W(3), the elliptic
quadric Q^-(5,2) of order (2,4) and its dual of order (4,2).  For each of
them it checks the axioms, identity (2.1) on points and on lines, and
Lemma 2.2.  For random pair labellings with alphabets of the least possible
size, and for A = I and a random A with |I \\ A| = N // 10, it computes the
families C_A and P_A in two ways:

  * from the label graph, as in Definition 1.2;
  * from sequences of flags, as in the proof of Proposition 1.4: every
    member of C_A comes from exactly 12 sequences counted by T_6 and every
    member of P_A from exactly 2 tuples counted by T_3.

It also checks Lemmas 3.1-3.5 and that C_A and P_A consist of the members
of C_I and P_I contained in A.  These checks test the definitions, not the
asymptotic estimates.

Run:  python small_gq_checks.py      (standard library only, under a minute)
"""

import random
from collections import Counter, defaultdict
from itertools import combinations, product


class Quadrangle:
    def __init__(self, n_points, lines):
        self.lines = [frozenset(l) for l in lines]
        self.vP, self.vL = n_points, len(self.lines)
        self.lines_on = [[] for _ in range(n_points)]
        for j, l in enumerate(self.lines):
            for p in l:
                self.lines_on[p].append(j)
        self.s = len(self.lines[0]) - 1
        self.t = len(self.lines_on[0]) - 1
        self.flags = [(p, j) for j, l in enumerate(self.lines) for p in sorted(l)]

    def dual(self):
        return Quadrangle(self.vL, [self.lines_on[p] for p in range(self.vP)])

    def projection(self, q, l):
        """The pair (m, p) with q I m I p I l, for q not on l."""
        hits = [(m, p) for m in self.lines_on[q] for p in self.lines[m] & self.lines[l]]
        assert len(hits) == 1, "projection axiom fails"
        return hits[0]


def from_points(points, lines):
    index = {v: i for i, v in enumerate(points)}
    return Quadrangle(len(points), [{index[v] for v in l} for l in lines])


def symplectic(q):
    """W(q) for a prime q: points of PG(3,q), totally isotropic lines."""
    def normal(v):
        lead = next(c for c in v if c)
        inv = pow(lead, q - 2, q)
        return tuple(c * inv % q for c in v)

    points = sorted({normal(v) for v in product(range(q), repeat=4) if any(v)})
    form = lambda u, w: (u[0] * w[1] - u[1] * w[0] + u[2] * w[3] - u[3] * w[2]) % q
    lines = set()
    for u, w in combinations(points, 2):
        if form(u, w) == 0:
            span = (tuple((a * x + b * y) % q for x, y in zip(u, w))
                    for a, b in product(range(q), repeat=2))
            lines.add(frozenset(normal(v) for v in span if any(v)))
    return from_points(points, lines)


def elliptic_quadric():
    """Q^-(5,2): singular points and totally singular lines of an elliptic form."""
    form = lambda v: (v[0] * v[1] + v[2] * v[3] + v[4] + v[4] * v[5] + v[5]) % 2
    points = [v for v in product((0, 1), repeat=6) if any(v) and form(v) == 0]
    lines = set()
    for u, w in combinations(points, 2):
        z = tuple(a ^ b for a, b in zip(u, w))
        if form(z) == 0:
            lines.add(frozenset((u, w, z)))
    return from_points(points, lines)


def check_quadrangle(G):
    s, t = G.s, G.t
    assert all(len(l) == s + 1 for l in G.lines)
    assert all(len(ls) == t + 1 for ls in G.lines_on)
    assert G.vP == (s + 1) * (s * t + 1) and G.vL == (t + 1) * (s * t + 1)
    assert all(len(a & b) <= 1 for a, b in combinations(G.lines, 2))
    # (2.1): M^2 = (s-1)(t+1) I + (s-t-2) M + (t+1) J, entry by entry.
    for H, a, b in ((G, s, t), (G.dual(), t, s)):
        nbr = [set().union(*(H.lines[j] for j in H.lines_on[p])) - {p} for p in range(H.vP)]
        for p in range(H.vP):
            for p2 in range(H.vP):
                rhs = (a + 1) * (b + 1) - (b + 1) if p == p2 else \
                    (a - b - 2) + (b + 1) if p2 in nbr[p] else b + 1
                assert len(nbr[p] & nbr[p2]) == rhs
    # Lemma 2.2: each flag occupies each position for exactly st pairs.
    count = Counter()
    for q in range(G.vP):
        for l in range(G.vL):
            if q not in G.lines[l]:
                m, p = G.projection(q, l)
                count[(q, m), 0] += 1
                count[(p, m), 1] += 1
                count[(p, l), 2] += 1
    assert all(count[o, i] == s * t for o in G.flags for i in range(3))


def least_alphabet(v):
    a = 2
    while a * (a - 1) // 2 < v:
        a += 1
    return a


def random_labelling(G, rng):
    pairs_x = list(combinations(range(least_alphabet(G.vP)), 2))
    pairs_y = list(combinations(range(least_alphabet(G.vL)), 2))
    f = [frozenset(e) for e in rng.sample(pairs_x, G.vP)]
    g = [frozenset(e) for e in rng.sample(pairs_y, G.vL)]
    return f, g


def other(pair, symbol):
    (z,) = pair - {symbol}
    return z


def label_graph(A, f, g):
    """Adjacency dict of Gamma_A; adj[u][v] is the flag carrying uv (Lemma 3.1)."""
    adj = defaultdict(dict)
    for o in A:
        (x1, x2), (y1, y2) = sorted(f[o[0]]), sorted(g[o[1]])
        for u, v in (((x1, y1), (x2, y2)), ((x1, y2), (x2, y1))):
            assert v not in adj[u]
            adj[u][v] = adj[v][u] = o
    assert sum(map(len, adj.values())) == 4 * len(A)
    degree = Counter((x, y) for o in A for x in f[o[0]] for y in g[o[1]])
    assert all(len(adj[v]) == d for v, d in degree.items())
    return adj


def cycles_from_graph(adj):
    """Unoriented separated six-cycles, each once, as lists of six flags in order."""
    found = []

    def grow(path, xs, ys):
        for w in adj[path[-1]]:
            if w <= path[0] or w[0] in xs or w[1] in ys:
                continue
            if len(path) < 5:
                grow(path + [w], xs | {w[0]}, ys | {w[1]})
            elif path[0] in adj[w] and path[1] < w:
                cyc = path + [w]
                found.append([adj[cyc[i - 1]][cyc[i]] for i in range(6)])

    for v in adj:
        grow([v], {v[0]}, {v[1]})
    return found


def paths_from_graph(G, adj, A, f, g):
    """Members of P_A with their signs, one entry per directed separated 3-path."""
    finv = {e: p for p, e in enumerate(f)}
    ginv = {e: l for l, e in enumerate(g)}
    found = []
    for v0 in adj:
        for v1 in adj[v0]:
            for v2 in adj[v1]:
                for v3 in adj[v2]:
                    vs = (v0, v1, v2, v3)
                    xs, ys = {v[0] for v in vs}, {v[1] for v in vs}
                    if len(xs) < 4 or len(ys) < 4:
                        continue
                    q = finv.get(frozenset((v0[0], v3[0])))
                    l = ginv.get(frozenset((v0[1], v3[1])))
                    if q is None or l is None or q in G.lines[l]:
                        continue
                    m, p = G.projection(q, l)
                    a = ((q, m), (p, m), (p, l))
                    if not set(a) <= A or f[p] & xs or g[m] & ys:
                        continue
                    o = (adj[v0][v1], adj[v1][v2], adj[v2][v3])
                    signs = {a[0]: 1, a[2]: 1, o[1]: 1, a[1]: -1, o[0]: -1, o[2]: -1}
                    found.append(signs)
    return found


def flags_at(A, f, g):
    at = defaultdict(list)
    for o in A:
        for x in f[o[0]]:
            for y in g[o[1]]:
                at[x, y].append(o)
    return at


def cycles_from_sequences(A, f, g):
    """Sequences (o_1..o_6) as in Section 8 with f(p_i) = {x_(i-1), x_i}."""
    at, found = flags_at(A, f, g), []

    def grow(seq, xs, ys):
        for o in at[xs[-1], ys[-1]]:
            if o == seq[-1]:
                continue
            x, y = other(f[o[0]], xs[-1]), other(g[o[1]], ys[-1])
            if len(seq) < 5:
                if x not in xs and y not in ys:
                    grow(seq + [o], xs + [x], ys + [y])
            elif x == xs[0] and y == ys[0]:
                found.append(seq + [o])

    for o in A:
        for x0, y0 in product(f[o[0]], g[o[1]]):
            grow([o], [x0, other(f[o[0]], x0)], [y0, other(g[o[1]], y0)])
    for seq in found:
        assert len({o[0] for o in seq}) == 6 and len({o[1] for o in seq}) == 6
    return found


def paths_from_tuples(G, A, f, g):
    """Tuples (o_1, o_2, o_3, q, l) as in Section 8, restricted to A."""
    at, found = flags_at(A, f, g), []
    for q in range(G.vP):
        for l in range(G.vL):
            if q in G.lines[l]:
                continue
            m, p = G.projection(q, l)
            a = ((q, m), (p, m), (p, l))
            if not set(a) <= A:
                continue
            for (x0, x3), (y0, y3) in product(
                    [tuple(f[q]), tuple(f[q])[::-1]], [tuple(g[l]), tuple(g[l])[::-1]]):
                for o1 in at[x0, y0]:
                    x1, y1 = other(f[o1[0]], x0), other(g[o1[1]], y0)
                    for o2 in at[x1, y1]:
                        x2, y2 = other(f[o2[0]], x1), other(g[o2[1]], y1)
                        for o3 in at[x2, y2]:
                            if (other(f[o3[0]], x2), other(g[o3[1]], y2)) != (x3, y3):
                                continue
                            o = (o1, o2, o3)
                            if (len({c[0] for c in o} | {q, p}) == 5
                                    and len({c[1] for c in o} | {l, m}) == 5
                                    and len({x0, x1, x2, x3}) == 4
                                    and len({y0, y1, y2, y3}) == 4
                                    and not f[p] & {x0, x1, x2, x3}
                                    and not g[m] & {y0, y1, y2, y3}):
                                found.append(frozenset(o + a))
    return found


def check_even_cover(signs, f, g):
    """Lemma 3.4: six symbols on each side, each used twice, signed sum zero."""
    use, total = Counter(), Counter()
    for (p, l), e in signs.items():
        for c in [("x", x) for x in f[p]] + [("y", y) for y in g[l]]:
            use[c] += 1
            total[c] += e
    assert sorted(use.values()) == [2] * 12 and not any(total.values())
    assert sum(1 for c in use if c[0] == "x") == 6


def families(G, A, f, g):
    adj = label_graph(A, f, g)
    cyc = cycles_from_graph(adj)
    C = {frozenset(c) for c in cyc}
    assert len(C) == len(cyc)                                    # Lemma 3.2
    for c in cyc:
        assert len({o[0] for o in c}) == 6 and len({o[1] for o in c}) == 6
        check_even_cover({o: (-1) ** i for i, o in enumerate(c)}, f, g)
    seqs = cycles_from_sequences(A, f, g)
    assert len(seqs) == 12 * len(C) and {frozenset(s) for s in seqs} == C

    directed = paths_from_graph(G, adj, A, f, g)
    count = Counter(frozenset(s) for s in directed)
    P = set(count)
    assert all(n == 2 for n in count.values())                  # Lemma 3.3
    for signs in directed:
        B = frozenset(signs)
        assert len(B) == 6
        pts, lns = Counter(o[0] for o in B), Counter(o[1] for o in B)
        (p, k1), = [(v, n) for v, n in pts.items() if n > 1]
        (m, k2), = [(v, n) for v, n in lns.items() if n > 1]
        assert k1 == k2 == 2 and (p, m) in B
        check_even_cover(signs, f, g)                            # Lemma 3.4
    tuples = paths_from_tuples(G, A, f, g)
    assert len(tuples) == 2 * len(P) and set(tuples) == P
    assert not C & P
    return C, P


def main():
    rng = random.Random(20261128)
    w2, w3, eq = symplectic(2), symplectic(3), elliptic_quadric()
    cases = [("W(2)", w2), ("W(3)", w3), ("Q-(5,2)", eq), ("dual of Q-(5,2)", eq.dual())]
    for name, G in cases:
        check_quadrangle(G)
        I = set(G.flags)
        for trial in range(2):
            f, g = random_labelling(G, rng)
            C, P = families(G, I, f, g)
            A = I - set(rng.sample(G.flags, len(G.flags) // 10))
            CA, PA = families(G, A, f, g)
            assert CA == {B for B in C if B <= A}                # Lemma 3.5
            assert PA == {B for B in P if B <= A}
            print(f"{name}, order ({G.s},{G.t}), labelling {trial}: "
                  f"|C_I|={len(C)} |P_I|={len(P)} |C_A|={len(CA)} |P_A|={len(PA)}")
    print("all checks passed")


if __name__ == "__main__":
    main()
