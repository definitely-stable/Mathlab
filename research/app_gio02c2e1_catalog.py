"""Finite rank-exactly-two catalog, K=2..6. Research reference only."""
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations
from math import comb, factorial, prod


@dataclass(frozen=True)
class Pattern:
    k:int
    vertices:int
    edges:tuple  # (u,v,multiplicity), u<v
    degrees:tuple
    beta:int
    automorphisms:int
    edge_orbits:tuple  # tuples of (u,v) support edges
    labeled_count:int


def _valid(edges,n):
    deg=Counter(v for e in edges for v in e)
    if len(deg)!=n or min(deg.values(),default=0)<2:
        return False
    seen={0}
    while True:
        expanded=seen|{v for a,b in edges for u,v in ((a,b),(b,a)) if u in seen}
        if expanded==seen:
            return len(seen)==n
        seen=expanded


def _image(edges,p):
    return tuple(sorted((min(p[u],p[v]),max(p[u],p[v])) for u,v in edges))


@lru_cache(maxsize=5)
def catalog(k):
    """Enumerate labeled multisets, then remove complete vertex orbits.

    Lexicographic minimum of sorted edge occurrences is the canonical
    representative. Parallel edges have no separate labels here.
    """
    if type(k) is not int or not 2<=k<=6:
        raise ValueError("catalog supports integer k=2..6")
    patterns=[]
    for n in range(2,k+1):
        possible=tuple(combinations(range(n),2))
        perms=tuple(permutations(range(n)))
        seen=set()
        for edges in combinations_with_replacement(possible,k):
            if edges in seen or not _valid(edges,n):
                continue
            orbit={_image(edges,p) for p in perms}
            assert edges==min(orbit)
            seen.update(orbit)
            autos=tuple(p for p in perms if _image(edges,p)==edges)
            assert len(orbit)*len(autos)==factorial(n)
            mult=Counter(edges)
            pending=set(mult)
            edge_orbits=[]
            while pending:
                u,v=min(pending)
                block=tuple(sorted({(min(p[u],p[v]),max(p[u],p[v])) for p in autos}))
                assert set(block)<=pending
                pending.difference_update(block)
                edge_orbits.append(block)
            deg=Counter(v for e in edges for v in e)
            patterns.append(Pattern(k,n,tuple((u,v,m) for (u,v),m in sorted(mult.items())),
                tuple(deg[v] for v in range(n)),k-n+1,len(autos),
                tuple(edge_orbits),len(orbit)))
    return tuple(patterns)


def _normalize(counts):
    """Bounded static reference: at most eight active vertices."""
    if not isinstance(counts,dict):
        raise ValueError("canonical edge multiplicity dictionary required")
    live={}
    for e,n in counts.items():
        if (type(e) is not tuple or len(e)!=2 or
            any(type(v) is not int or v<0 for v in e) or e[0]>=e[1] or
            type(n) is not int or n<0):
            raise ValueError("invalid edge or multiplicity")
        if n:
            live[e]=n
    if len({v for e in live for v in e})>8:
        raise ValueError("static reference limited to eight active vertices")
    return live


def _edge(u,v):
    return (min(u,v),max(u,v))


def _weight(pattern,labels,counts,skip=None):
    value=1
    for u,v,a in pattern.edges:
        if (u,v)==skip:
            continue
        n=counts.get(_edge(labels[u],labels[v]),0)
        if n<a:
            return 0
        value*=comb(n,a)
    return value


def weighted_counts(counts,k):
    """Exact non-induced counts per pattern via injective vertex maps.

    Divide by multiplicity-preserving VERTEX automorphisms, not by
    permutations of parallel owner instances. This is a static bounded
    oracle, not the production local engine or a work-budget guarantee.
    """
    counts=_normalize(counts)
    vertices=sorted({v for e in counts for v in e})
    result=[]
    for p in catalog(k):
        numerator=sum(_weight(p,labels,counts) for labels in
                      permutations(vertices,p.vertices))
        value,remainder=divmod(numerator,p.automorphisms)
        assert not remainder
        result.append(value)
    return tuple(result)


def rooted_delta(counts,k,edge,new_count):
    """Exact signed per-pattern count delta for ONE multiplicity edit.

    Root one representative per support-edge orbit. Enumerate both
    endpoint orientations and all injective assignments of other
    vertices. Divide by the SETWISE root-edge stabilizer order.
    Static bounded reference, not a local dynamic algorithm.
    """
    counts=_normalize(counts)
    target=dict(counts)
    target[edge]=new_count
    target=_normalize(target)
    vertices=sorted({v for e in counts.keys()|target.keys() for v in e})
    if len(vertices)>8:
        raise ValueError("union limited to eight active vertices")
    old=counts.get(edge,0)
    if old==new_count:
        return (0,)*len(catalog(k))
    out=[]
    others=[v for v in vertices if v not in edge]
    for p in catalog(k):
        mult={(u,v):a for u,v,a in p.edges}
        total=0
        for orbit in p.edge_orbits:
            r,s=orbit[0]
            a=mult[r,s]
            diff=comb(new_count,a)-comb(old,a)
            if not diff:
                continue
            numerator=0
            remaining=[i for i in range(p.vertices) if i not in (r,s)]
            for ends in (edge,edge[::-1]):
                for tail in permutations(others,len(remaining)):
                    labels=dict(zip(remaining,tail))
                    labels[r],labels[s]=ends
                    numerator+=_weight(p,labels,counts,(r,s))
            stabilizer,rem=divmod(p.automorphisms,len(orbit))
            assert not rem
            value,rem=divmod(numerator,stabilizer)
            assert not rem
            total+=diff*value
        out.append(total)
    return tuple(out)
