"""Finite counts used in Proposition 9.1 and Appendix A.

Each of the six flags of a configuration B carries a vector whose four
nonzero entries lie in F_5^* and sum to 4.  Every symbol used by B lies in
the supports of exactly two flags, so B defines a multigraph on the six
flags with twelve edges.  For signs eps, the relation sum eps(o) u_o = 0
holds iff, on every edge c = (tail, head), the entry at the head equals
-eps(tail) * eps(head) times the entry at the tail.  We count the
assignments of a value in F_5^* to each edge for which every vertex sum
is 4.  Dividing by 51**6 gives the probability of the relation.  The
orientation of each edge is arbitrary and does not affect the count.

Vertex numbering for a projective configuration:
0 = a_0 = (q, m), 1 = a_1 = (p, m), 2 = a_2 = (p, l), 3, 4, 5 = o_1, o_2, o_3.

Run:  python f5_flow_counts.py
"""

from collections import Counter
from itertools import combinations, product

NONZERO = (1, 2, 3, 4)


def count_assignments(edges, signs):
    """Number of edge values in F_5^* giving vertex sum 4 at all six vertices."""
    half = len(edges) // 2

    def table(part):
        sums = Counter()
        for values in product(NONZERO, repeat=len(part)):
            total = [0] * 6
            for (tail, head), v in zip(part, values):
                total[tail] += v
                total[head] += -signs[tail] * signs[head] * v
            sums[tuple(x % 5 for x in total)] += 1
        return sums

    left, right = table(edges[:half]), table(edges[half:])
    return sum(n * right.get(tuple((4 - x) % 5 for x in key), 0)
               for key, n in left.items())


PALETTE_SIZE = sum(1 for u in product(NONZERO, repeat=4) if sum(u) % 5 == 4)

# Cyclic configuration: a six-cycle with every edge doubled.
CYCLIC = [(i, (i + 1) % 6) for i in range(6)] * 2

# Projective configuration: point side, then line side.
PROJECTIVE = [(1, 2), (1, 2), (0, 3), (3, 4), (4, 5), (0, 5),
              (0, 1), (0, 1), (2, 3), (3, 4), (4, 5), (2, 5)]

for graph in (CYCLIC, PROJECTIVE):
    assert all(sum(v in e for e in graph) == 4 for v in range(6))


def main():
    alternating = (1, -1, 1, -1, 1, -1)
    cyclic = count_assignments(CYCLIC, alternating)
    projective = []
    for positive in combinations(range(6), 3):
        if 0 in positive:
            signs = tuple(1 if v in positive else -1 for v in range(6))
            projective.append(count_assignments(PROJECTIVE, signs))
    print("palette size:", PALETTE_SIZE)
    print("cyclic, alternating signs:", cyclic)
    print("projective, ten balanced sign patterns: min", min(projective),
          "sum", sum(projective))
    assert (PALETTE_SIZE, cyclic, min(projective), sum(projective)) == \
        (51, 5643, 5175, 53838)


if __name__ == "__main__":
    main()
