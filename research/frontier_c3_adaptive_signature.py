"""Choose the smallest feasible signature dimension in the fixed (4,5) policy.

All counts are exact integer subset counts, not equality proofs or times.
The unchanged native worker still compares full radix-five keys.
"""
from math import comb
from frontier_c3_w38_shard import (inputs, identity, counts, signature_census,
                                    BUCKET_CAP, SHARD_SUM_CAP)
from frontier_c3_weighted_shards import minimax, equal_ranges

MAX_N=1280
MAX_H=5
WORKERS=2
PAIR_CAP=comb(MAX_N,2)
PLAN_CAP=5**MAX_H*MAX_N
CENSUS_CAP=2*PLAN_CAP


def refinement(coarse,fine):
    """The routing matrix is nested: drop the most significant base-five digit."""
    B=len(coarse)
    if B<1 or len(fine)!=5*B:
        raise ValueError("adjacent signature dimensions required")
    projected=tuple(tuple(sum(fine[b+j*B][k] for j in range(5))
                          for k in range(3)) for b in range(B))
    if projected!=tuple(tuple(row) for row in coarse):
        raise ArithmeticError("signature refinement census mismatch")
    return True


def profile(geometry,indices,h,k=WORKERS,bucket_cap=BUCKET_CAP,sum_cap=SHARD_SUM_CAP):
    n,d,S,I,_=inputs(geometry,indices,h,max_n=MAX_N,max_h=MAX_H)
    if (h not in (4,5) or type(k) is not int or not 1<=k<=5**h
            or type(bucket_cap) is not int or not 0<=bucket_cap<=BUCKET_CAP
            or type(sum_cap) is not int or not 0<=sum_cap<=SHARD_SUM_CAP):
        raise ValueError("invalid bounded adaptive resource policy")
    B=5**h
    rows=signature_census(S,I,h,max_updates=2*B*n)
    total=counts(n)
    if len(rows)!=B or tuple(sum(row[j] for row in rows) for j in range(3))!=total:
        raise ArithmeticError("independent census mismatch")
    weights=tuple(sum(row) for row in rows)
    R,opt=minimax(weights,k)
    base=equal_ranges(B,k)
    peak=max(max(row) for row in rows)
    average_lower=max((v+B-1)//B for v in total)
    if peak<average_lower:
        raise ArithmeticError("bucket pigeonhole invariant")
    limits=dict(bucket=bucket_cap,sums=sum_cap,pairs=PAIR_CAP,plan=PLAN_CAP)
    blockers=[]
    if peak>bucket_cap: blockers.append("BUCKET_CAP")
    if opt>sum_cap: blockers.append("SUM_CAP")
    if total[1]>PAIR_CAP: blockers.append("PAIR_CAP")
    if B*n>PLAN_CAP: blockers.append("PLAN_CAP")
    return dict(identity=identity(geometry,I,h,max_n=MAX_N,max_h=MAX_H),
                h=h,caps=limits,census_cap=2*B*n,rows=rows,ranges=R,checked=total,
                total_sums=sum(total),max_bucket_keys=peak,bucket_lower_bound=average_lower,
                optimal_max_sums=opt,lower_bound=max(max(weights),(sum(weights)+k-1)//k),
                equal_max_sums=max(sum(weights[a:b]) for a,b in base),
                shards=tuple(dict(interval=(a,b),checked=tuple(sum(rows[i][j] for i in range(a,b))
                            for j in range(3)),sums=sum(weights[a:b])) for a,b in R),
                status="PLAN_FEASIBLE" if not blockers else "PLAN_INFEASIBLE",
                blockers=tuple(blockers))


def schedule(geometry,indices,k=WORKERS,bucket_cap=BUCKET_CAP,sum_cap=SHARD_SUM_CAP):
    """Evaluate h=4, then h=5 only if necessary; never split a full bucket."""
    a=profile(geometry,indices,4,k,bucket_cap,sum_cap)
    profiles=[a]
    if a["status"]!="PLAN_FEASIBLE":
        b=profile(geometry,indices,5,k,bucket_cap,sum_cap)
        refinement(a["rows"],b["rows"])
        if b["max_bucket_keys"]>a["max_bucket_keys"]:
            raise ArithmeticError("nested refinement increased maximum bucket")
        profiles.append(b)
    chosen=profiles[-1]
    return dict(schema="frontier-c3-adaptive-signature-v1",workers=k,
                max_n=MAX_N,max_h=MAX_H,policy=(4,5),profiles=tuple(profiles),
                selected=chosen["h"] if chosen["status"]=="PLAN_FEASIBLE" else None,
                status=chosen["status"])
