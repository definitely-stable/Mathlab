"""C3-overlapping: private-boundary certificates and exact finite gluing."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb

from frontier_c2_codegrees import checked
from frontier_c3_cross_block import D6_TOTAL, BBO_TOTAL
from gio_resilience import source_first_d6, source_first_bbo


def private_owners(edges):
    return frozenset(i for i,d in Counter(i for e in edges for i in e).items() if d==1)


def private_gate(vertices,edges,threshold=7,max_edges=18):
    """Exhaustive sufficient gate; explicitly refuse larger enumerations."""
    V,E=checked(vertices,edges,6)
    if type(threshold) is not int or threshold<1 or type(max_edges) is not int or max_edges<0:
        raise ValueError("positive threshold and nonnegative budget required")
    if len(E)>max_edges:
        return dict(status="BUDGET_EXCEEDED",admissible=None,minimum=None,witness=None)
    low=None
    witness=None
    for j in range(2,len(E)+1):
        for S in combinations(E,j):
            n=len(private_owners(S))
            if low is None or n<low:
                low,witness=n,S
    ok=low is None or low>=threshold
    return dict(status="PASS" if ok else "FAIL",admissible=ok,minimum=low,
                witness=None if ok else witness)


def introduction_order(vertices,edges,order=None):
    """Exact 2-overlap gate via monotone reverse peeling."""
    V,E=checked(vertices,edges,6)
    if order is None:
        alive=set(E)
        load=Counter(i for e in E for i in e)
        peeled=[]
        while alive:
            eligible=[e for e in alive if sum(load[i]==1 for i in e)>=4]
            if not eligible:
                return dict(admissible=False,order=None,stuck=tuple(sorted(alive)),
                            used=None,upper=(len(V)-2)//4 if len(V)>=6 else 0)
            e=min(eligible)
            alive.remove(e);peeled.append(e)
            load.subtract(e)
        order=tuple(reversed(peeled))
    else:
        order=tuple(tuple(sorted(e)) for e in order)
        if len(order)!=len(E) or set(order)!=set(E):
            raise ValueError("exact permutation of original sixsets required")
    used=set()
    overlap=[]
    for e in order:
        overlap.append(len(used.intersection(e)))
        used.update(e)
    ok=all(n<=2 for n in overlap)
    upper=max(0,(len(V)-2)//4)
    if ok and len(E)>upper:
        raise ArithmeticError("introduction count bound failed")
    return dict(admissible=ok,order=order,stuck=None,used=tuple(sorted(used)),
                overlaps=tuple(overlap),upper=upper)


def greedy_overlap(vertices,edges):
    """Overlap-prioritized, bounded finite extraction, no optimality claim."""
    V,E=checked(vertices,edges,6)
    left=set(E)
    used=set()
    chosen=[]
    while left:
        eligible=[e for e in left if len(used.intersection(e))<=2]
        if not eligible:
            break
        e=min(eligible,key=lambda a:(-len(used.intersection(a)),a))
        chosen.append(e);left.remove(e);used.update(e)
    z=introduction_order(V,chosen,chosen)
    if not z["admissible"] or any(len(used.intersection(e))<=2 for e in left):
        raise ArithmeticError("greedy extraction failed")
    return dict(edges=tuple(chosen),remaining=tuple(sorted(left)),**z)


def actual_overlap(model,available=None):
    V=tuple(range(len(model["flags"])))
    A=set(V) if available is None else set(available)
    if not A<=set(V):
        raise ValueError("invalid available owners")
    D=source_first_d6(model,A);B=source_first_bbo(model,A)
    if set(D)&set(B):
        raise ArithmeticError("historical classes overlap")
    E=tuple(sorted(set(D)|set(B)))
    z=greedy_overlap(V,E)
    z["classes"]={e:"D6" if e in D else "BBo" for e in E}
    return z


def local_table(q,table):
    """Small generic exact relative density, with all proper marginals iid."""
    if type(q) is not int or q<2 or q>3:
        raise ValueError("small alphabet 2 or 3 for finite oracle")
    rows=tuple(product(range(q),repeat=6))
    if set(table)!=set(rows) or any(type(v) not in (int,Q) or v<0 for v in table.values()):
        raise ValueError("complete nonnegative rational density table required")
    for axis in range(6):
        buckets=Counter()
        for row,v in table.items():
            buckets[row[:axis]+row[axis+1:]]+=v
        if set(buckets.values())!={q}:
            raise ValueError("not exact proper-marginal density")
    return dict(table)


def finite_product(q,vertices,factors,T=(),max_states=2**16):
    """Literal product and relative marginal; generic finite oracle only."""
    vertices=tuple(vertices)
    V,E=checked(vertices,factors,6)
    if type(max_states) is not int or max_states<1:
        raise ValueError("positive state budget required")
    if any(tuple(sorted(e))!=e for e in factors):
        raise ValueError("canonical factor owner order required")
    T=tuple(T)
    if len(T)!=len(set(T)) or not set(T)<=set(V):
        raise ValueError("valid marginal owner subset required")
    if type(q) is not int or q<2 or q>3:
        raise ValueError("small alphabet 2 or 3 for finite oracle")
    if q**len(V)>max_states:
        raise ValueError("finite product exceeds explicit state budget")
    tables={e:local_table(q,factors[e]) for e in E}
    pos={v:i for i,v in enumerate(V)}
    axes={e:tuple(pos[v] for v in e) for e in E}
    query=tuple(pos[v] for v in T)
    marginal=Counter()
    for x in product(range(q),repeat=len(V)):
        w=Q(1)
        for e in E:
            w*=tables[e][tuple(x[i] for i in axes[e])]
            if not w:
                break
        marginal[tuple(x[i] for i in query)]+=w
    normalizer=Q(sum(marginal.values()),q**len(V))
    out={x:Q(w,q**(len(V)-len(T))) for x,w in marginal.items()}
    return dict(normalizer=normalizer,marginal=out,
                normalized=None if not normalizer else {x:w/normalizer for x,w in out.items()})


def parity_product(vertices,edges):
    """Exact Walsh expansion for abstract binary f_E=1+chi_E."""
    V,E=checked(vertices,edges,6)
    coeff=Counter({frozenset():1})
    for e in E:
        S=frozenset(e)
        coeff.update({a^S:w for a,w in list(coeff.items())})
    return dict(coefficients=dict(coeff),normalizer=coeff[frozenset()],
                low_support={a:w for a,w in coeff.items() if 0<len(a)<=6})


def density_barrier(probabilities):
    """Bessel lower bound for exact <=5-wise iid global density."""
    lower=Q(0)
    count=0
    for p,q in probabilities:
        if type(p) not in (int,Q) or type(q) not in (int,Q) or not 0<p<1 or not 0<=q<=1:
            raise ValueError("exact probability pair with 0<p<1 required")
        p,q=Q(p),Q(q)
        lower+=(p-q)**2/(p*(1-p))
        count+=1
    return dict(events=count,chi_square_lower=lower,density_sup_lower=1+lower)


def overlap_risk(n_d6,n_bbo,N=None):
    """Conditional exact risk decrease under private gate, not gate proof."""
    if any(type(n) is not int or n<0 for n in (n_d6,n_bbo)):
        raise ValueError("nonnegative motif counts required")
    n=n_d6+n_bbo
    if N is not None and (type(N) is not int or N<0 or (n>0 and n>N-5)):
        raise ValueError("violates necessary private-gate size bound")
    pD,pB=Q(D6_TOTAL,51**6),Q(BBO_TOTAL,51**6)
    b=n_d6*pD/(1-pD)+n_bbo*pB/(1-pB)
    return dict(motifs=n,R2_change=Q(0),R3_decrease=n_d6*pD+n_bbo*pB,
                chi_square_lower=b,density_sup_lower=1+b)


def interaction_order_barrier(vertices,blocks):
    """Hard-zero bound for supplied disjoint sixsets, irrespective of iid."""
    V,E=checked(vertices,blocks,6)
    used=set()
    for e in E:
        if used.intersection(e):
            raise ValueError("disjoint blocks required for operator bound")
        used.update(e)
    return dict(blocks=len(E),minimum_interaction_order=len(E),
                named_owners=len(used))
