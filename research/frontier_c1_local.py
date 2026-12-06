"""Classical bounded-weight energy and exact source-ID projection ledgers.

Reference only: no external theorem execution and no novelty claim.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations

from frontier_c1_energy import checked


def _weight(v):
    return sum(x != 0 for x in v)


def _sum(a, b):
    return tuple((x+y) % 5 for x, y in zip(a, b))


def weighted_energy(weights):
    """Integer nonnegative measure with positive weights on distinct keys.

    Empty-dimensional tuple is permitted (projection to the zero space).
    """
    if not weights:
        raise ValueError("nonempty finite measure required")
    dim = len(next(iter(weights)))
    for v, mu in weights.items():
        if (type(v) is not tuple or len(v) != dim or
                any(type(x) is not int or not 0 <= x < 5 for x in v) or
                type(mu) is not int or mu <= 0):
            raise ValueError("canonical GF5 vectors and positive integer weights required")
    sums = Counter()
    for u, a in weights.items():
        for v, b in weights.items():
            sums[_sum(u, v)] += a*b
    n = sum(weights.values())
    m = len(weights)
    w = max(map(_weight, weights))
    l2_sq = sum(mu*mu for mu in weights.values())
    norm_cap = sum(4**_weight(v)*mu*mu for v, mu in weights.items())
    energy = sum(x*x for x in sums.values())
    return dict(N=n, M=m, w=w, l2_sq=l2_sq, max_multiplicity=max(weights.values()),
                E2=energy, sumset=len(sums), E2_weighted_bound=norm_cap**2,
                E2_uniform_bound=16**w*l2_sq**2,
                normalized_indexed_E2=Fraction(energy,n**3),
                distinct_image_K=Fraction(len(sums),m),
                distinct_image_K_lower=Fraction(m,16**w))


def _named(named):
    rows = tuple((i, tuple(v)) for i, v in named)
    if any(type(i) is not int or i < 0 for i, _ in rows):
        raise ValueError("source IDs must be nonnegative integers")
    if len({i for i, _ in rows}) != len(rows):
        raise ValueError("duplicate source ID")
    checked(v for _, v in rows)
    return dict(rows)


def _split(rows, keep):
    dim = len(next(iter(rows.values())))
    keep = tuple(keep)
    if (any(type(i) is not int or not 0 <= i < dim for i in keep)
            or len(set(keep)) != len(keep)):
        raise ValueError("invalid projection coordinates")
    drop = tuple(i for i in range(dim) if i not in set(keep))
    return keep, drop


def _project(v, keep):
    return tuple(v[i] for i in keep)


def _subset_sum(rows, ids, coords):
    return tuple(sum(rows[i][j] for i in ids) % 5 for j in coords)


def _disjoint_count(groups):
    return sum(a.isdisjoint(b) for a,b in combinations(groups,2))


def checksum_lift_certificate(named, keep):
    """Sufficient, not necessary, reflection gate for balanced relations."""
    rows = _named(named)
    keep, drop = _split(rows, keep)
    checksums = {sum(v)%5 for v in rows.values()}
    variable_drop = tuple(j for j in drop
                          if len({v[j] for v in rows.values()}) > 1)
    # No need for a checksum if every omitted coordinate is already constant.
    reflected = not variable_drop or (len(variable_drop)==1 and len(checksums)==1)
    return dict(keep=keep, drop=drop, variable_drop=variable_drop,
                constant_checksum=len(checksums)==1,
                reflection_certified=reflected)


def projection_trade_ledger(named, keep, k):
    rows = _named(named)
    keep, drop = _split(rows, keep)
    if type(k) is not int or k not in (2,3) or len(rows) > 24:
        raise ValueError("reference scope: k=2 or 3, at most 24 source IDs")
    buckets = defaultdict(lambda: defaultdict(list))
    for ids in combinations(sorted(rows), k):
        a = _subset_sum(rows, ids, keep)
        b = _subset_sum(rows, ids, drop)
        buckets[a][b].append(frozenset(ids))
    true = false = 0
    example = None
    for residual in buckets.values():
        for sets in residual.values():
            true += _disjoint_count(sets)
        for left,right in combinations(residual.values(), 2):
            for a in left:
                for b in right:
                    if a.isdisjoint(b):
                        false += 1
                        if example is None:
                            example = (tuple(sorted(a)),tuple(sorted(b)))
    mu = Counter(_project(v,keep) for v in rows.values())
    return dict(k=k, source_ids=tuple(sorted(rows)), original=true,
                projected=true+false, false_projected=false, false_example=example,
                energy=weighted_energy(mu),
                lift=checksum_lift_certificate(rows.items(),keep))


def star_classes(model, columns, side, owner):
    """Actual source star and <=4 first-coefficient classes, no relabeling."""
    if side not in ("point","line"):
        raise ValueError("typed side required")
    if type(owner) is not int or owner < 0:
        raise ValueError("invalid star owner")
    rows = checked(columns)
    if len(rows) != len(model["flags"]):
        raise ValueError("original flag/column cardinality mismatch")
    ap,al = model["aP"],model["aL"]
    if side=="point":
        labels=model["f"]
        coordinate=lambda x:x
        pos=0
        keep=tuple(range(ap,ap+al))
    else:
        labels=model["g"]
        coordinate=lambda x:ap+x
        pos=1
        keep=tuple(range(ap))
    if owner>=len(labels):
        raise ValueError("invalid star owner")
    first=coordinate(min(labels[owner]))
    groups=defaultdict(list)
    for i,(p,l) in enumerate(model["flags"]):
        v=rows[i]
        support=set(model["f"][p]) | {ap+x for x in model["g"][l]}
        if (len(v)!=ap+al or sum(v)%5!=4 or
                {j for j,x in enumerate(v) if x}!=support):
            raise ValueError("not a literal GIO checksum-4 column")
        if (p,l)[pos]==owner:
            groups[v[first]].append((i,v))
    if not groups:
        raise ValueError("empty star")
    if not 1<=len(groups)<=4:
        raise ArithmeticError("invalid first-coefficient partition")
    return keep, dict(sorted(groups.items()))
