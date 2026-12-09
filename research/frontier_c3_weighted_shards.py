"""Exact minimax contiguous scheduling for the trusted range-sharded verifier.

Weights are integer counts of exact subset keys, not measured execution times.
A plan is not a proof of uniqueness; only the unchanged aggregate gate is.
"""
from math import comb
from frontier_c3_w38_shard import (inputs, identity, counts, partition,
                                    signature_census, BUCKET_CAP, SHARD_SUM_CAP)

MAX_N=1152
H=4
WORKERS=2
PAIR_CAP=comb(MAX_N,2)
PLAN_CAP=625*MAX_N


def weights_ok(weights,k):
    w=tuple(weights)
    if (not w or any(type(x) is not int or x<0 for x in w)
            or type(k) is not int or not 1<=k<=len(w)):
        raise ValueError("nonnegative integer weights and nonempty worker ranges required")
    return w


def greedy(w,cap):
    """Minimum number of nonempty contiguous ranges with load <= cap."""
    if max(w)>cap:
        return None
    ranges=[]; lo=0; load=0
    for i,x in enumerate(w):
        if load+x>cap:
            ranges.append((lo,i));lo=i;load=0
        load+=x
    ranges.append((lo,len(w)))
    return tuple(ranges)


def minimax(weights,k):
    w=weights_ok(weights,k)
    lo=max(max(w),(sum(w)+k-1)//k); hi=sum(w)
    while lo<hi:
        mid=(lo+hi)//2
        R=greedy(w,mid)
        if R is not None and len(R)<=k: hi=mid
        else: lo=mid+1
    cap=lo
    R=list(greedy(w,cap))
    # Nonnegative weights allow further splits without increasing load.
    while len(R)<k:
        i=next(i for i,(a,b) in enumerate(R) if b-a>1)
        a,b=R[i];R[i:i+1]=[(a,a+1),(a+1,b)]
    R=partition(R,len(w))
    if max(sum(w[a:b]) for a,b in R)!=cap:
        raise ArithmeticError("minimax reconstruction mismatch")
    if cap>0:
        q=greedy(w,cap-1)
        if q is not None and len(q)<=k:
            raise ArithmeticError("minimax lower bound failure")
    return R,cap


def equal_ranges(B,k):
    return tuple((i*B//k,(i+1)*B//k) for i in range(k))


def schedule(geometry,indices,k=WORKERS):
    n,d,S,I,_=inputs(geometry,indices,H,max_n=MAX_N)
    rows=signature_census(S,I,H,max_updates=2_000_000)
    if len(rows)!=5**H or tuple(sum(row[j] for row in rows) for j in range(3))!=counts(n):
        raise ArithmeticError("independent routing census mismatch")
    w=tuple(sum(row) for row in rows)
    R,opt=minimax(w,k)
    base=equal_ranges(len(w),k)
    peak=max(max(row) for row in rows)
    # Exact per-worker resource feasibility, independent of equality check.
    limits=dict(bucket=BUCKET_CAP,sums=SHARD_SUM_CAP,pairs=PAIR_CAP,plan=PLAN_CAP)
    blockers=[]
    if peak>BUCKET_CAP: blockers.append("BUCKET_CAP")
    if opt>SHARD_SUM_CAP: blockers.append("SUM_CAP")
    if comb(n,2)>PAIR_CAP: blockers.append("PAIR_CAP")
    if len(rows)*n>PLAN_CAP: blockers.append("PLAN_CAP")
    return dict(schema="frontier-c3-weighted-range-v1",identity=identity(geometry,I,H,max_n=MAX_N),
                workers=k,max_n=MAX_N,caps=limits,rows=rows,ranges=R,
                checked=counts(n),total_sums=sum(w),max_bucket_keys=peak,
                optimal_max_sums=opt,lower_bound=max(max(w),(sum(w)+k-1)//k),
                equal_ranges=base,equal_max_sums=max(sum(w[a:b]) for a,b in base),
                shards=tuple(dict(interval=(a,b),checked=tuple(sum(rows[i][j] for i in range(a,b))
                            for j in range(3)),sums=sum(w[a:b])) for a,b in R),
                status="PLAN_FEASIBLE" if not blockers else "PLAN_INFEASIBLE",
                blockers=tuple(blockers))
