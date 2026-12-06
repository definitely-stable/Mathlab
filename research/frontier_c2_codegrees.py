"""Frontier C2: exact finite source-hypergraph ledgers; no external theorem engine."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from math import comb, perm


def _integer(x, minimum=0):
    return type(x) is int and x >= minimum


def _ceil(x):
    x=Q(x)
    return -(-x.numerator//x.denominator)


def checked(vertices, edges, k):
    if not _integer(k,2):
        raise ValueError("uniformity must be integer >=2")
    v=tuple(vertices)
    if any(not _integer(i) for i in v) or len(set(v))!=len(v):
        raise ValueError("named distinct nonnegative vertices required")
    vs=set(v)
    out=[]
    for edge in edges:
        e=tuple(edge)
        if len(e)!=k or any(not _integer(i) or i not in vs for i in e) or len(set(e))!=k:
            raise ValueError("malformed original uniform edge")
        out.append(tuple(sorted(e)))
    if len(set(out))!=len(out):
        raise ValueError("duplicate source sixset; no silent multiplicity")
    return tuple(sorted(v)), tuple(sorted(out))


def _orders(caps,k):
    if not caps or any(not _integer(j,1) or j>k or not _integer(b,1)
                       for j,b in caps.items()):
        raise ValueError("positive integer caps on orders 1..k required")
    return tuple(sorted(caps))


def degrees(vertices,edges,k):
    v,e=checked(vertices,edges,k)
    counts={j:Counter() for j in range(1,k+1)}
    for edge in e:
        for j,c in counts.items():
            c.update(combinations(edge,j))
    return counts


def max_codegrees(vertices,edges,k):
    return {j:max(c.values(),default=0) for j,c in degrees(vertices,edges,k).items()}


def extract_capped(vertices,edges,k,caps):
    v,edges=checked(vertices,edges,k)
    orders=_orders(caps,k)
    counts={j:Counter() for j in orders}
    chosen=[]
    for edge in edges:
        subs={j:tuple(combinations(edge,j)) for j in orders}
        if any(counts[j][s]>=caps[j] for j in orders for s in subs[j]):
            continue
        chosen.append(edge)
        for j in orders:
            counts[j].update(subs[j])
    saturated={j:tuple(sorted(s for s,n in counts[j].items() if n==caps[j]))
               for j in orders}
    return dict(edges=tuple(chosen),saturated=saturated,
                max_degrees={j:max(c.values(),default=0) for j,c in counts.items()})


def hybrid_lower(k,q,M,caps,deletion_orders,upper):
    """The lower bound is conditional on resilience and original Delta_j <= upper[j]."""
    if not _integer(k,2) or not _integer(q) or not _integer(M,1):
        raise ValueError("bad integer resilience parameters")
    orders=set(_orders(caps,k))
    a=tuple(deletion_orders)
    if any(not _integer(j,1) for j in a) or len(set(a))!=len(a) or not set(a)<=orders:
        raise ValueError("bad deletion order partition")
    b=orders-set(a)
    if set(upper)!=b or any(not _integer(x) for x in upper.values()):
        raise ValueError("one valid degree upper bound per remaining order required")
    S=sum((Q(j*comb(k,j),caps[j]) for j in a),Q(0))
    R=1+sum((Q(comb(k,j)*max(0,upper[j]-caps[j]),caps[j]) for j in b),Q(0))
    deletion_branch=_ceil(Q(q+1)/S) if S else None
    count_branch=_ceil(Q(M)/R)
    lower=count_branch if deletion_branch is None else min(deletion_branch,count_branch)
    return dict(S=S,R=R,deletion_branch=deletion_branch,count_branch=count_branch,lower=lower)


def degree_cap_plan(q,M,k=6,p=Q(5175,51**6)):
    if not _integer(k,2) or not _integer(q) or not _integer(M,1):
        raise ValueError("bad integer resilience parameters")
    if type(p) not in (int,Q) or not 0<p<=1:
        raise ValueError("probability must be exact and positive")
    p=Q(p)
    cap=_ceil(Q(k*M,q+1))
    proof=hybrid_lower(k,q,M,{1:cap},(1,),{})
    if proof["lower"]!=M:
        raise ArithmeticError("degree cap proof failed")
    return dict(k=k,q=q,M=M,cap=cap,lower=M,retain_half_budget=M//(2*cap),
                p=p,mean_lower=p*M,tail_threshold=p*M/2,
                exponent_lower=p*p*M/(2*k*cap),
                deletion_lower_at_threshold=p*M/(2*cap))


def paired_block_example(r):
    if not _integer(r,2):
        raise ValueError("integer r>=2 required")
    m,L=r**4,r**2
    if m*L>100000:
        raise ValueError("finite reference capped at 100000 edges")
    edges=tuple((2*i,2*i+1,*range(2*m+4*((i+j)%m),2*m+4*((i+j)%m)+4))
                for i in range(m) for j in range(L))
    return tuple(range(6*m)),edges,dict(m=m,L=L,q=m//2,M=m*L-(m//2)*L)


def d6_envelope(j,d):
    if not _integer(j,1) or j>6 or not _integer(d,1):
        raise ValueError("orders 1..6 and positive physical degree required")
    return 1 if j==6 else perm(6,j)*4**j*d**(5-j)


def bbo_residual_envelope(j,d):
    if not _integer(j,1) or j>3 or not _integer(d,1):
        raise ValueError("residual orders 1..3 and positive physical degree required")
    return perm(3,j)*4**j*d**(3-j)


def role_ledger(model,available,core=None):
    """Literal physical/source crosscheck; only genuine named IDs, no relabeling."""
    from gio_resilience import source_first_d6, source_first_bbo, physical_bbo
    from hyp105_aa4_branch_a_integrated_referee import actual_edges, physical_d6
    v=tuple(range(len(model["flags"])))
    avail=tuple(available)
    active=avail if core is None else tuple(core)
    for ids in (avail,active):
        if any(not _integer(i) or i not in v for i in ids) or len(set(ids))!=len(ids):
            raise ValueError("invalid original available/core IDs")
    A,C=set(avail),set(active)
    if not C<=A:
        raise ValueError("core not contained in available IDs")
    d6=source_first_d6(model,C)
    bbo=source_first_bbo(model,A,C)
    # D6 is restricted to C; BBo residuals in C, all six in A.
    if d6!=physical_d6(model,C) or bbo!=physical_bbo(model,A,C):
        raise ArithmeticError("independent source/physical census mismatch")
    if set(d6)&set(bbo):
        raise ArithmeticError("D6/BBo sixset overlap")
    adj,owner=actual_edges(model,C)
    d=max((len(x) for x in adj.values()),default=1)
    d6deg=max_codegrees(v,d6,6)
    bbo_total=max_codegrees(v,bbo,6)
    bbo_res={j:Counter() for j in range(1,4)}
    # Mixed role key (j residual, k anchor), with disjoint typed selections.
    mixed={}
    role_rows=[]
    for ids,paths in bbo.items():
        path=min(paths)
        res=tuple(sorted(owner[tuple(sorted((a,b)))] for a,b in zip(path,path[1:])))
        anchors=tuple(sorted(set(ids)-set(res)))
        if len(set(res))!=3 or len(anchors)!=3 or not set(res)<=C or not set(ids)<=A:
            raise ArithmeticError("invalid original roles")
        role_rows.append((ids,res,anchors))
        for j in range(1,4):
            bbo_res[j].update(combinations(res,j))
        for j in range(4):
            for k in range(4):
                if not j+k:
                    continue
                count=mixed.setdefault((j,k),Counter())
                count.update((x,y) for x in combinations(res,j) for y in combinations(anchors,k))
    resdeg={j:max(c.values(),default=0) for j,c in bbo_res.items()}
    for j,value in d6deg.items():
        if value>d6_envelope(j,d):
            raise ArithmeticError("D6 envelope exceeded")
    for j,value in resdeg.items():
        if value>bbo_residual_envelope(j,d):
            raise ArithmeticError("BBo residual envelope exceeded")
    return dict(vertices=v,available=tuple(sorted(A)),core=tuple(sorted(C)),
                d6=tuple(sorted(d6)),bbo=tuple(sorted(bbo)),d=d,
                d6_max=d6deg,bbo_total_max=bbo_total,bbo_residual_max=resdeg,
                bbo_mixed_max={key:max(c.values(),default=0) for key,c in mixed.items()},
                role_rows=tuple(role_rows),
                combined_max=max_codegrees(v,tuple(d6)+tuple(bbo),6))
