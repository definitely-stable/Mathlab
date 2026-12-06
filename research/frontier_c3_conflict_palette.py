"""C3: original J-separated motifs and verified pairwise-independent GF5 blocks."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from random import Random

from frontier_c2_codegrees import checked
from frontier_c2_d6_heavy import conflict_graph
from gio_resilience import source_first_d6, source_first_bbo


def _integer(x,lo=0):
    return type(x) is int and x>=lo


def separated_pack(vertices,edges,pairs,K,initial=(),q=None,k=6):
    V,E=checked(vertices,edges,k)
    V=set(V)
    if not _integer(K) or (q is not None and (not _integer(q) or q>=len(V))):
        raise ValueError("valid integer conflict cap and deletion budget required")
    initial=tuple(initial)
    Z0=set(initial)
    if len(initial)!=len(Z0) or not Z0<=V or any(not _integer(i) for i in initial):
        raise ValueError("invalid original deletion IDs")
    adj={i:set() for i in V}
    seen=set()
    for pair in pairs:
        a=tuple(pair)
        if len(a)!=2 or len(set(a))!=2 or not set(a)<=V or any(not _integer(i) for i in a):
            raise ValueError("simple original conflict pair required")
        p=tuple(sorted(a))
        if p in seen:
            raise ValueError("duplicate conflict pair")
        seen.add(p)
        i,j=p
        adj[i].add(j);adj[j].add(i)
    for e in E:
        if any(adj[i].intersection(e) for i in e):
            raise ValueError("internally conflicting motif")
    high={i for i in V if len(adj[i])>K}
    blocked=high|Z0
    start=len(blocked)
    selected=[]
    for e in E:
        if not blocked.intersection(e):
            selected.append(e)
            blocked.update(e)
            blocked.update(j for i in e for j in adj[i])
    union={i for e in selected for i in e}
    if (len(union)!=k*len(selected) or any(adj[i]&union for i in union)
            or any(not blocked.intersection(e) for e in E)):
        raise ArithmeticError("separation or maximality failed")
    if len(high)>2*len(seen)//(K+1) or len(blocked)>start+k*(K+1)*len(selected):
        raise ArithmeticError("deletion ledger failed")
    lower=None if q is None or start>q else (q-start)//(k*(K+1))+1
    # Conditional on resilience only; do not silently certify the premise.
    return dict(edges=tuple(selected),high=tuple(sorted(high)),blocked=tuple(sorted(blocked)),
                initial_cost=start,conditional_lower=lower,
                consistent_with_resilience=lower is None or len(selected)>=lower,
                conflict_edges=len(seen))


def c4_lower(degree,codegrees):
    codegrees=tuple(codegrees)
    if not _integer(degree) or len(codegrees)!=6 or any(not _integer(d) for d in codegrees):
        raise ValueError("degree and six nonnegative codegrees required")
    return max(0,degree-sum(codegrees))


@lru_cache(maxsize=1)
def palette():
    P=tuple(a for a in product(range(1,5),repeat=4) if sum(a)%5==4)
    if len(P)!=51:
        raise ArithmeticError("incorrect palette")
    return P


def typed_supports(model,ids):
    ids=tuple(ids)
    if len(ids)!=6 or len(set(ids))!=6 or any(not _integer(i) or i>=len(model["flags"]) for i in ids):
        raise ValueError("six distinct original source IDs required")
    return tuple(tuple((0,x) for x in sorted(model["f"][model["flags"][i][0]]))+
                 tuple((1,y) for y in sorted(model["g"][model["flags"][i][1]]))
                 for i in ids)


def dual_edges(supports):
    """Connected 4-regular typed multigraph with exactly 12 coordinate edges."""
    supports=tuple(tuple(s) for s in supports)
    if (len(supports)!=6 or any(len(s)!=4 or len(set(s))!=4 for s in supports)
            or len(set(map(frozenset,supports)))!=6):
        raise ValueError("six distinct weight-four supports required")
    incidence=defaultdict(list)
    for i,s in enumerate(supports):
        for j,c in enumerate(s):
            incidence[c].append((i,j))
    if len(incidence)!=12 or any(len(v)!=2 for v in incidence.values()):
        raise ValueError("each coordinate must occur exactly twice")
    edges=tuple(tuple(v) for _,v in sorted(incidence.items()))
    reached={0}
    for _ in range(5):
        for (i,_),(j,_) in edges:
            if i in reached or j in reached:
                reached.update((i,j))
    if len(reached)!=6:
        raise ValueError("disconnected owner multigraph")
    return edges


@lru_cache(maxsize=1)
def signs():
    # One representative per global reversal, owner zero positive.
    return tuple(tuple(1 if i in plus else -1 for i in range(6))
                 for pair in combinations(range(1,6),2) for plus in ((0,)+pair,))


def bad_assignment(patterns,edges):
    """Only full 3v3 signs; proper subsets impossible for connected dual."""
    return any(all((sig[i]*patterns[i][a]+sig[j]*patterns[j][b])%5==0
                   for (i,a),(j,b) in edges) for sig in signs())


@lru_cache(maxsize=1)
def seed_rows():
    forms=((1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,0,1),(0,1,1))
    out=[]
    for x in product(range(3),repeat=3):
        a=tuple(sum(i*j for i,j in zip(f,x))%3 for f in forms)
        for y,z in product(range(17),repeat=2):
            out.append(tuple(17*a[i]+(y+i*z)%17 for i in range(6)))
    return tuple(out)


def probability_bound():
    p=Q(10*4**7,51**6)
    expected=7803*p
    if not 0<expected<1:
        raise ArithmeticError("probabilistic method gate failed")
    return dict(per_sign_count=4**7,signs=10,rows=7803,p_bad_upper=p,
                expected_bad_upper=expected,success_lower=1-expected)


def verified_table(supports,seed=0,max_trials=32):
    """Bounded reproducible search; failure explicit, no runtime guarantee."""
    if not _integer(seed) or not _integer(max_trials,1):
        raise ValueError("nonnegative seed and positive trial cap required")
    edges=dual_edges(supports)
    P=palette()
    rng=Random(seed)
    for trial in range(1,max_trials+1):
        perms=[]
        for _ in range(6):
            p=list(range(51));rng.shuffle(p);perms.append(tuple(p))
        rows=tuple(tuple(perms[i][a] for i,a in enumerate(row)) for row in seed_rows())
        if not any(bad_assignment(tuple(P[a] for a in row),edges) for row in rows):
            verify_table(supports,rows)
            return dict(permutations=tuple(perms),rows=rows,trial=trial,
                        probability=probability_bound())
    raise RuntimeError("no verified table within bounded trial budget")


def verify_table(supports,rows):
    """Full exact safety + all pair marginals, independent of generator."""
    edges=dual_edges(supports)
    rows=tuple(tuple(row) for row in rows)
    if len(rows)!=7803 or any(len(row)!=6 or any(not _integer(a) or a>=51 for a in row) for row in rows):
        raise ValueError("7803 six-index rows required")
    P=palette()
    if any(bad_assignment(tuple(P[a] for a in row),edges) for row in rows):
        raise ValueError("forbidden balanced relation")
    for i,j in combinations(range(6),2):
        c=Counter((row[i],row[j]) for row in rows)
        if len(c)!=51**2 or set(c.values())!={3}:
            raise ValueError("not exactly pairwise independent")
    return True


def actual_pack(model,K,available=None,q=None):
    V=tuple(range(len(model["flags"])))
    A=set(V) if available is None else set(available)
    if not A<=set(V):
        raise ValueError("invalid available IDs")
    d=source_first_d6(model,A);b=source_first_bbo(model,A)
    if set(d)&set(b):
        raise ArithmeticError("historical classes overlap")
    E=tuple(sorted(set(d)|set(b)))
    for e in E:
        dual_edges(typed_supports(model,e))
    J=conflict_graph(model,V)
    pairs=tuple((i,j) for i in J for j in J[i] if i<j)
    z=separated_pack(V,E,pairs,K,set(V)-A,q)
    z["classes"]={e:"D6" if e in d else "BBo" for e in E}
    return z
