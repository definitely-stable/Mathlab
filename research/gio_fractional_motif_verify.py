"""Solver-free verifier for finite original-flag motif packing certificates."""
from fractions import Fraction as Q
from itertools import combinations
from collections import Counter
import hashlib
import json

COST = {"D6": 5643, "BBo_produced": 5175}
DENOMINATOR = 51**6
MAX_N = 768
MAX_EDGES = 5000


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parse_graph(n, available, edges):
    require(type(n) is int and 0 <= n <= MAX_N, "bad n")
    require(isinstance(available, list) and all(type(i) is int and 0 <= i < n for i in available)
            and available == sorted(set(available)), "bad available IDs")
    live = set(available)
    require(isinstance(edges, list) and len(edges) <= MAX_EDGES, "bad edge list")
    parsed = []
    for row in edges:
        require(isinstance(row, list) and len(row) == 2, "bad edge row")
        kind, ids = row
        require(isinstance(kind, str) and kind in COST and isinstance(ids, list)
                and len(ids) == 6 and all(type(i) is int for i in ids)
                and ids == sorted(set(ids)) and set(ids) <= live, "bad original sixset")
        parsed.append((tuple(ids), kind))
    require(parsed == sorted(parsed) and len({ids for ids, _ in parsed}) == len(parsed),
            "noncanonical or duplicate sixset")
    return parsed


def graph_hash(n, available, edges):
    parse_graph(n, available, edges)
    raw = json.dumps([n, available, edges], separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(raw.encode("ascii")).hexdigest()


def rational(x):
    require(isinstance(x, str) and len(x) <= 10000, "bad rational encoding")
    try:
        v = Q(x)
    except (ValueError, ZeroDivisionError, OverflowError) as exc:
        raise ValueError("invalid rational") from exc
    require(v >= 0 and str(v) == x, "noncanonical or negative rational")
    return v


def verify_pair(n, parsed, row, weighted):
    require(isinstance(row, dict), "bad LP row")
    p, d = row["primal"], row["dual"]
    require(isinstance(p, list) and len(p) == len(parsed)
            and isinstance(d, list) and len(d) == n, "bad certificate dimensions")
    p, d = list(map(rational, p)), list(map(rational, d))
    load = [Q(0)]*n
    active = set()
    lower = Q(0)
    for (ids, kind), w in zip(parsed, p):
        cost = COST[kind] if weighted else 1
        lower += cost*w
        require(sum(d[i] for i in ids) >= cost, "uncovered dual edge")
        for i in ids:
            load[i] += w
            active.add(i)
    require(all(v <= 1 for v in load), "primal capacity")
    require(all(d[i] == 0 for i in range(n) if i not in active), "nonzero isolated dual")
    upper = sum(d)
    require(lower <= upper, "weak duality")
    require(rational(row["lower"]) == lower and rational(row["upper"]) == upper, "false objective")
    require(row["status"] == ("EXACT" if lower == upper else "BOUNDED"), "false status")
    return lower, upper


def verify_profile(parsed, profile):
    # Independent direct enumeration by rank; check all incidence mass identities.
    sets = [set(ids) for ids, _ in parsed]
    for j in range(1,7):
        counts = Counter(sub for e in sets for sub in combinations(sorted(e), j))
        hist = Counter(counts.values())
        row = profile[str(j)]
        require(row["positive_subsets"] == len(counts)
                and row["max_codegree"] == max(counts.values(), default=0)
                and row["histogram"] == {str(k):v for k,v in sorted(hist.items())},
                "false codegree profile")
        # Each sixset contributes exactly binom(6,j) incidences.
        from math import comb
        require(sum(counts.values()) == comb(6,j)*len(parsed), "bad mass identity")


def verify_case(case):
    n, available, edges = case["n"], case["available"], case["edges"]
    parsed = parse_graph(n, available, edges)
    require(case["graph_sha256"] == graph_hash(n, available, edges), "graph identity")
    verify_profile(parsed, case["codegrees"])
    kinds = Counter(kind for _, kind in parsed)
    require(case["D6"] == kinds["D6"] and case["produced_BBo"] == kinds["BBo_produced"], "false class counts")
    # Independent pairwise bitset intersection, not the producer posting lists.
    masks = [sum(1 << i for i in ids) for ids, _ in parsed]
    overlap = Counter((a & b).bit_count() for a, b in combinations(masks, 2))
    require(case["pair_intersection_histogram"] == {str(j): overlap[j] for j in range(7)}, "false pair intersection histogram")
    lo, hi = verify_pair(n, parsed, case["unweighted"], False)
    wlo, whi = verify_pair(n, parsed, case["weighted"], True)
    packing = case["greedy_packing"]
    require(isinstance(packing, list) and all(type(i) is int and 0 <= i < len(parsed) for i in packing)
            and packing == sorted(set(packing)), "invalid greedy indices")
    used = set()
    for i in packing:
        ids = set(parsed[i][0])
        require(not used & ids, "greedy packing overlap")
        used |= ids
    require(lo >= len(packing) and wlo >= sum(COST[parsed[i][1]] for i in packing),
            "weaker than integral baseline")
    require(hi <= Q(len(available),6), "weaker than uniform cover")
    require(rational(case["entropy_lower_nats"]) == wlo/DENOMINATOR,
            "false entropy lower")
    hit = (lo.numerator + lo.denominator - 1)//lo.denominator
    require(type(case["restricted_columns_lower"]) is int and case["restricted_columns_lower"] == hit,
            "false Cartesian restriction lower")
    return lo, hi, wlo, whi
