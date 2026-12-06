"""Exact GF(5) energy and support-4 PFR input gates (reference only)."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import comb, factorial

PALETTE = tuple(z for z in product(range(1, 5), repeat=4) if sum(z) % 5 == 4)


def checked(columns):
    a = tuple(tuple(v) for v in columns)
    if not a or not a[0]:
        raise ValueError("nonempty positive-dimensional set required")
    if any(len(v) != len(a[0]) or any(type(x) is not int or not 0 <= x < 5
                                    for x in v) for v in a):
        raise ValueError("canonical GF5 coordinates required")
    if len(set(a)) != len(a):
        raise ValueError("duplicate columns; multiset model is different")
    return a


def add(a, b):
    return tuple((x+y) % 5 for x, y in zip(a, b))


def sum_vectors(a, ids):
    return tuple(sum(a[i][j] for i in ids) % 5 for j in range(len(a[0])))


def ordered_counts(a, k):
    if k not in (2, 3):
        raise ValueError("k=2 or 3")
    result = Counter({(0,)*len(a[0]): 1})
    for _ in range(k):
        next_counts = Counter()
        for v, count in result.items():
            for x in a:
                next_counts[add(v, x)] += count
        result = next_counts
    return result


def subset_groups(a, k):
    groups = defaultdict(list)
    for ids in combinations(range(len(a)), k):
        groups[sum_vectors(a, ids)].append(frozenset(ids))
    return groups


def distinct_trade_count(groups):
    return sum(not (x & y) for rows in groups.values()
               for x, y in combinations(rows, 2))


def energy_ledger(columns, triples=True):
    a = checked(columns)
    n = len(a)
    if triples and n > 20:
        raise ValueError("triple oracle capped at 20 columns")
    pairs = subset_groups(a, 2)
    t2 = distinct_trade_count(pairs)
    p = sum(i not in ids for i, v in enumerate(a)
            for ids in pairs.get(add(v, v), ()))
    r = ordered_counts(a, 2)
    e2 = sum(v*v for v in r.values())
    i2 = 4*sum(len(v)**2 for v in pairs.values())
    out = dict(n=n, E2=e2, I2=i2, T2=t2, P=p, sumset=len(r),
               E2_identity=2*n*n-n+4*p+8*t2,
               I2_identity=4*comb(n, 2)+8*t2)
    if triples:
        groups = subset_groups(a, 3)
        t3 = distinct_trade_count(groups)
        out.update(T3=t3, I3=36*sum(len(v)**2 for v in groups.values()),
                   E3=sum(v*v for v in ordered_counts(a, 3).values()),
                   I3_identity=36*(comb(n, 3)+2*t3+2*max(n-4, 0)*t2))
    return out


def cyclic_mul(a, b):
    result = [0]*5
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            result[(i+j) % 5] += x*y
    return result


def fourier_energy(columns, k):
    a = checked(columns)
    m = len(a[0])
    if k not in (2, 3) or m > 3:
        raise ValueError("reference Fourier scope: k=2,3; dimension <=3")
    total = [0]*5
    for xi in product(range(5), repeat=m):
        coeff = [0]*5
        for v in a:
            coeff[sum(x*y for x, y in zip(xi, v)) % 5] += 1
        norm = cyclic_mul(coeff, [coeff[-i % 5] for i in range(5)])
        power = [1,0,0,0,0]
        for _ in range(k):
            power = cyclic_mul(power, norm)
        for i, x in enumerate(power):
            total[i] += x
    if len(set(total[1:])) != 1 or (total[0]-total[1]) % (5**m):
        raise ArithmeticError("character orthogonality certificate failed")
    return (total[0]-total[1]) // (5**m)


def sparse_support_gate(columns):
    a = checked(columns)
    n = len(a)
    supports = [frozenset(i for i, x in enumerate(v) if x) for v in a]
    if any(len(s) != 4 for s in supports) or len(set(supports)) != n:
        raise ValueError("exact weight-four and distinct support required")
    delta = max(Counter(i for s in supports for i in s).values())
    d = 2*sum(not (s & t) for s, t in combinations(supports, 2))
    counts = ordered_counts(a, 2)
    weight8 = [c for v, c in counts.items() if sum(x != 0 for x in v) == 8]
    d_lower = n*max(0, n-1-4*(delta-1))
    e2 = sum(c*c for c in counts.values())
    return dict(n=n, delta=delta, D=d, D_lower=d_lower,
                weight8_representations=sum(weight8),
                max_weight8_rep=max(weight8, default=0),
                sumset=len(counts), K=Fraction(len(counts), n),
                K_lower=Fraction(d_lower, 70*n),
                E2=e2, E2_sharp_bound=70*d+n*(n*n-d),
                E2_bound=(67+4*delta)*n*n,
                normalized_E2=Fraction(e2, n**3))


def gq_columns(model, scheme="dependent"):
    """Literal typed support from original GQ flags, no geometry resampling."""
    if scheme not in ("constant", "dependent"):
        raise ValueError("unknown coefficient assignment")
    a_p, a_l = model["aP"], model["aL"]
    result = []
    for e, (p, ell) in enumerate(model["flags"]):
        support = (*model["f"][p], *(a_p+i for i in model["g"][ell]))
        if len(set(support)) != 4:
            raise ValueError("malformed typed support")
        palette = (1,1,1,1) if scheme == "constant" else PALETTE[(e*7+p+ell) % len(PALETTE)]
        row = [0]*(a_p+a_l)
        for i, x in zip(support, palette):
            row[i] = x
        result.append(tuple(row))
    return checked(result)
