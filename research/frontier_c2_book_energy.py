"""Exact compatible arc-book join and conditional expanded LOW arithmetic."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations
from math import comb

from frontier_c2_d6_general import _canonical_cycle_rows, _cycle_arcs, gap_bounds
from frontier_c2_mixed import mixed_bounds, container_gate
from frontier_c2_codegrees import max_codegrees
from gio_generalized_gq import balanced_ledger
from hyp105_aa4_branch_a_integrated_referee import actual_edges, source_d6, canonical_cycle


def _subsets(items):
    items=tuple(sorted(items))
    for j in range(len(items)+1):
        yield from combinations(items,j)


def interior(path):
    if (not 2<=len(path)<=6 or any(len(v)!=2 for v in path) or
            any(len({v[i] for v in path})!=len(path) for i in (0,1))):
        raise ValueError("proper typed arc required")
    return frozenset((i,v[i]) for v in path[1:-1] for i in (0,1))


def compatible_count(left,right):
    """Exact count using subset incidence, no path-pair enumeration."""
    left=tuple(tuple(a) for a in left)
    right=tuple(tuple(b) for b in right)
    if len(set(left))!=len(left) or len(set(right))!=len(right):
        raise ValueError("distinct arcs required")
    for a in left+right:
        interior(a)
    if not left or not right:
        return 0
    endpoints=(left[0][0],left[0][-1])
    if (any((a[0],a[-1])!=endpoints for a in left+right)
            or len({len(a) for a in left})!=1 or len({len(b) for b in right})!=1
            or len(left[0])+len(right[0])!=8):
        raise ValueError("same ordered endpoints and complementary lengths required")
    # Index the shorter interior masks to reduce the index size.
    if len(left[0])<len(right[0]):
        left,right=right,left
    index=Counter(S for b in right for S in _subsets(interior(b)))
    total=0
    for a in left:
        k=sum((-1)**len(S)*index[S] for S in _subsets(interior(a)))
        if not 0<=k<=len(right):
            raise ArithmeticError("invalid inclusion-exclusion count")
        total+=k
    return total


def exact_books(model,available,caps,motifs=None,verify_full=False):
    upper=gap_bounds(caps)
    available=tuple(available)
    rows=_canonical_cycle_rows(model,available,motifs)
    if verify_full:
        full=_canonical_cycle_rows(model,available,None)
        if rows!=full:
            raise ValueError("full census claim failed")
    paths=defaultdict(set)
    uses=defaultdict(set)
    multiplicity=Counter()
    for ids,cycle in rows.items():
        for l in range(1,6):
            for a in _cycle_arcs(cycle,l):
                key=(l,a[0],a[-1])
                paths[key].add(a)
                uses[key].add(ids)
                multiplicity[key]+=1
    counts={key:len(z) for key,z in paths.items()}
    compat={}
    for (l,u,v),a in paths.items():
        key=l,u,v
        b=paths.get((6-l,u,v),())
        compat[key]=compatible_count(a,b)
        if not multiplicity[key]<=compat[key]<=len(a)*len(b):
            raise ArithmeticError("compatible join envelope failed")
        if verify_full and multiplicity[key]!=compat[key]:
            raise ArithmeticError("full census not closed under compatible joins")
    for l in range(1,6):
        if sum(n for k,n in multiplicity.items() if k[0]==l)!=12*len(rows):
            raise ArithmeticError("oriented split count failed")
    bad={key for key,v in counts.items() if v>caps[key[0]]}
    charge={name:{l:0 for l in range(2,6)} for name in ("product","compatible","membership")}
    for l,u,v in bad:
        if l==1:
            raise ArithmeticError("invalid simple edge cap")
        charge["product"][l]+=counts[l,u,v]*counts.get((6-l,u,v),0)
        charge["compatible"][l]+=compat[l,u,v]
        charge["membership"][l]+=multiplicity[l,u,v]
    removed=set().union(*(uses[key] for key in bad)) if bad else set()
    good={k:v for k,v in rows.items() if k not in removed}
    lower={name:max(0,len(rows)-sum(n//2 for n in z.values())) for name,z in charge.items()}
    if not lower["product"]<=lower["compatible"]<=lower["membership"]<=len(good):
        raise ArithmeticError("loss hierarchy failed")
    actual=max_codegrees(range(len(model["flags"])),good,6)
    if any(actual[j]>upper[j] for j in actual):
        raise ArithmeticError("retained codegree bound failed")
    return dict(rows=rows,good=good,paths=dict(paths),sizes=counts,compatible=compat,
                membership=dict(multiplicity),bad=bad,charges=charge,lower=lower,
                actual=actual,upper=upper)


def joined_cycle(model,available,a,b):
    """Literal independent witness validator for a single complementary pair."""
    if len(a)+len(b)!=8 or a[0]!=b[0] or a[-1]!=b[-1]:
        raise ValueError("complementary paths required")
    if interior(a)&interior(b):
        return None
    cycle=canonical_cycle(tuple(a)+tuple(b[-2:0:-1]))
    _,owners=actual_edges(model,available)
    ids=tuple(sorted(owners[tuple(sorted((u,v)))]
                     for u,v in zip(cycle,cycle[1:]+cycle[:1])))
    if source_d6(model,ids)!=cycle:
        raise ArithmeticError("compatible pair did not lift")
    return ids,cycle


def _ceil(x):
    return -(-x.numerator//x.denominator)


def expanded_low_gate(r,X,deleted,balance=1,C0=Q(1),c0=Q(1)):
    """Conditional inherited LOW arithmetic, not a test of geometric premises.

    D6_A<=X*r^6 and original LOW must be established separately.
    External constants passed to balanced_ledger are hypothetical unless certified.
    """
    if (type(r) is not int or r<1 or type(X) not in (int,Q) or X<1
            or type(deleted) is not int or deleted<0):
        raise ValueError("positive geometry order, X>=1 and integer deletion required")
    X=Q(X)
    z=balanced_ledger(balance,C0,c0)
    w,err,rho,rho_cap=(Q(z[key]) for key in ("walk_lower","error_budget_each","rho","rho_cap"))
    L6,L4,E,D,I0=(int(z[key]) for key in ("L6","L4","E","D","improper_coefficient"))
    q3=z["q3"]
    a=w*w/(16*q3*q3*L6)
    n=z["N_upper"]
    J0=z["combined_J_upper"]
    Cstar=4*n+2*J0
    H=max(1,_ceil(2*balance**2*Cstar*X/a))
    check=dict(order=r>=2**32,cap=deleted<=rho_cap*r**4,
        scaled_radius=deleted<=rho*r**4/X,
        improper=I0<=err*r,
        endpoint=E*E*X<=err*err*r,
        inner=D**8*X*X<=err**8*r,
        deleted=12*balance**2*q3*q3*L6*X*deleted<=err*err*r**4)
    endpoint_lower=a*r**6/X
    selected_lower=endpoint_lower/2
    loss_upper=Q(balance**2*Cstar*r**6,H+1)
    if loss_upper>selected_lower:
        raise ArithmeticError("pencil loss arithmetic failed")
    return dict(conditional_admissible=all(check.values()),checks=check,
                X=X,formal_external_constants=z["FORMAL_ONLY"],
                moment_upper=q3*q3*L6*X*r**6,
                bbo_lower=w*r**6/4,endpoint_lower=endpoint_lower,
                selected_lower=selected_lower,pencil_loss_upper=loss_upper,H=H,
                source_deletion_radius=rho*r**4/X,L6=L6,L4=L4,
                physical_degree_upper=int(z["T"])*r,K=z["max_source_conflict_degree"],
                N_upper=n*r**4)


def expanded_container_gate(s,t,N,r,X,deleted,balance=1,C0=Q(1),c0=Q(1)):
    """Conditional one-step structural gate, using actual GQ vertex count formula."""
    if (any(type(v) is not int or v<1 for v in (s,t,N,r,balance)) or
            min(s,t)!=r or max(s,t)>balance*r or N!=(s+1)*(t+1)*(s*t+1)):
        raise ValueError("exact balanced source count required")
    z=expanded_low_gate(r,X,deleted,balance,C0,c0)
    if not z["conditional_admissible"]:
        return dict(low=z,container=None)
    e=_ceil(z["selected_lower"])
    # The theorem may truncate to exactly e while retaining every degree cap.
    upper=mixed_bounds(s,t,z["physical_degree_upper"],z["K"],z["H"])["total"]
    upper={j:min(n,e) for j,n in upper.items()}
    return dict(low=z,container=container_gate(N,e,upper,r),selected=e,upper=upper)
