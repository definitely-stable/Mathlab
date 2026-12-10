"""Exact two-owner guarded block optimization, not a global optimum claim."""
from itertools import product
from collections import defaultdict
from subprocess import TimeoutExpired

from frontier_c3_guarded_recoloring import (P,P_INDEX,score,verify_old,anchor_pattern)
from frontier_c3_anchored_motif_census import census
from frontier_c3_exceptional_mass import signs
from frontier_c3_conditional_flow import literal_final
from frontier_c3_forbidden_spectrum import spectrum
from frontier_c3_marginal_geometry import geometry_bounds

class Limit(Exception):
    pass


def block_rows(S,I,events,R,domains,eval_cap=50_000_000):
    """Factorized literal objective; join only compatible outside-anchor digits.

    Charges events, projected candidate keys, matched assignments, output rows.
    No coefficient probability or old uniqueness premise for these rows.
    """
    leave=len(I);target=set(S[leave]);base=[0]*51
    single=[{v:[0]*51 for v in D} for D in domains]
    joint={v:[0]*51 for v in product(*domains)}
    work=matches=0
    def charge(k=1):
        nonlocal work
        if work+k>eval_cap:raise Limit()
        work+=k
    for e in events:
        charge()
        ids,sg,_=e
        active=tuple(j for j,i in enumerate(R) if i in ids)
        if not active:
            p=anchor_pattern(S,e,I,leave)
            if p is not None:base[p]+=1
            continue
        r={}
        for j,i in enumerate(ids):
            if i==leave or i in R:continue
            eps=1 if j in sg else -1
            for c,a in zip(S[i],P[I[i]]):r[c]=(r.get(c,0)+eps*a)%5
        union=set().union(*(S[R[j]] for j in active))
        if any(a for c,a in r.items() if c not in union and c not in target):continue
        outside=tuple(sorted(union-target))
        need=tuple(-r.get(c,0)%5 for c in outside)
        eps={j:1 if ids.index(R[j]) in sg else -1 for j in active}
        sa=1 if ids.index(leave) in sg else -1
        def values(j):
            support=S[R[j]]
            for v in domains[j]:
                charge()
                a={c:eps[j]*p%5 for c,p in zip(support,P[v])}
                yield v,tuple(a.get(c,0) for c in outside),tuple(a.get(c,0) for c in S[leave])
        def record(row,a,b=(0,0,0,0)):
            nonlocal matches
            charge();matches+=1
            p=P_INDEX.get(tuple(-sa*(r.get(c,0)+x+y)%5 for c,x,y in zip(S[leave],a,b)))
            if p is not None:row[p]+=1
        if len(active)==1:
            j=active[0]
            for v,k,a in values(j):
                if k==need:record(single[j][v],a)
        else:
            index=defaultdict(list)
            for w,k,b in values(1):index[k].append((w,b))
            for v,k,a in values(0):
                for w,b in index.get(tuple((x-y)%5 for x,y in zip(need,k)),()):
                    record(joint[v,w],a,b)
    out={}
    for v,w in joint:
        charge()
        out[v,w]=tuple(a+b+c+d for a,b,c,d in zip(base,single[0][v],single[1][w],joint[v,w]))
    return out,dict(charged=work,matched=matches)


def block(program,verify_program,census_program,work,dim,split,S,I,R,domains,*,
          min_changes=0,nonworse=True,query_cap=52,work_cap=200_000_000,
          eval_cap=50_000_000,event_cap=200_000,timeout=180):
    """Complete optimum in explicitly supplied two-owner rectangle.

    The certified input is mandatory. Remove both owners. Exact first
    spectrum guards the first insertion; exact second spectrum guards
    all second values for each legal first value. No intermediate
    assignment published. UNKNOWN yields no candidate or optimum.
    """
    S=tuple(map(tuple,S));I=tuple(I);R=tuple(R);domains=tuple(map(tuple,domains));n=len(I)
    geometry_bounds(dim,split,S)
    if (len(S)!=n+1 or not 2<=n<=768 or dim>84 or len(R)!=2 or len(set(R))!=2
            or any(type(i) is not int or not 0<=i<n for i in R)
            or len(domains)!=2 or any(not D or len(set(D))!=len(D) or
                any(type(v) is not int or not 0<=v<51 for v in D) for D in domains)
            or any(type(v) is not int or not 0<=v<51 for v in I)
            or type(min_changes) is not int or not 0<=min_changes<=2 or type(nonworse) is not bool
            or any(type(x) is not int or not 0<=x<=cap for x,cap in
                   zip((query_cap,work_cap,eval_cap,event_cap),(52,200_000_000,50_000_000,200_000)))):
        raise ValueError("bounded two-owner block required")
    initial=verify_old(verify_program,work,dim,S[:-1],I)
    def unknown(reason):
        return dict(status="UNKNOWN",reason=reason,assignment=None,optimum=None,initial=initial)
    q=census(census_program,dim,split,S,weighted=False)
    if q["status"]!="COMPLETE":return unknown("CENSUS")
    size=sum(3 if len(ids)==4 else 10 for ids in q["motifs"])
    if size>event_cap:return unknown("EVENT_CAP")
    E=tuple((ids,s,0) for ids in q["motifs"] for s in signs(len(ids)))
    baseline=literal_final(S,E,I,n)
    try:rows,ledger=block_rows(S,I,E,R,domains,eval_cap)
    except Limit:return unknown("EVAL_CAP")
    if tuple(I[i] for i in R) in rows and rows[tuple(I[i] for i in R)]!=baseline:
        raise ArithmeticError("baseline row mismatch")
    others=tuple(i for i in range(n) if i not in R)
    T=tuple(S[i] for i in others);B=tuple(I[i] for i in others)
    calls=used=0;stages=[]
    def guard(T,B):
        nonlocal calls,used
        if calls>=query_cap or used>=work_cap:raise Limit("GUARD_CAP")
        calls+=1
        try:z=spectrum(program,dim,T,B,budget=work_cap-used,timeout=timeout)
        except TimeoutExpired:raise Limit("TIMEOUT")
        if z["status"]!="COMPLETE":raise Limit("WORK_CAP")
        used+=z["posting_visits"]+z["fibre_rows"]
        return z["allowed"]
    try:
        first=guard(T+(S[R[0]],),B)
        feasible=[]
        for a in domains[0]:
            if a not in first:continue
            second=guard(T+(S[R[0]],S[R[1]]),B+(a,))
            stages.append((a,second))
            feasible.extend((a,b) for b in domains[1] if b in second)
    except Limit as e:return unknown(str(e))
    def changes(v):return sum(x!=I[i] for i,x in zip(R,v))
    eligible=[v for v in feasible if changes(v)>=min_changes and
              (not nonworse or score(rows[v])<=score(baseline))]
    def order(v):return score(rows[v]),changes(v),v
    single_best=min((v for v in eligible if changes(v)<=1),key=order,default=None)
    receipt=dict(initial=initial,owners=R,domains=domains,baseline=baseline,initial_assignment=I,
                 guard_first=first,guard_second=tuple(stages),feasible=tuple(sorted(feasible)),
                 eligible=tuple(sorted(eligible)),candidate_scores=tuple((v,score(rows[v])) for v in sorted(rows)),
                 single_best=single_best,queries=calls,guard_work=used,event_count=len(E),eval=ledger,
                 min_changes=min_changes,nonworse=nonworse)
    if not eligible:return dict(receipt,status="NO_FEASIBLE",assignment=None,optimum=None)
    best=min(eligible,key=order);A=list(I)
    for i,v in zip(R,best):A[i]=v
    row=literal_final(S,E,A,n)
    if row!=rows[best]:raise ArithmeticError("literal final row disagreement")
    final=verify_old(verify_program,work,dim,S[:-1],A)
    z=spectrum(program,dim,S,A,budget=200_000_000,timeout=timeout)
    if z["status"]!="COMPLETE":return unknown("FINAL_SPECTRUM")
    if tuple(sum(x) for x in z["counts"])!=row:raise ArithmeticError("independent final spectrum")
    return dict(receipt,status="COMPLETE",qualification="EXACT_TWO_OWNER_DOMAIN_OPTIMUM",
                assignment=tuple(A),optimum=best,final=final,final_row=row,
                final_score=score(row),allowed=z["allowed"],independent_final_counts=z["counts"])


def active_pair(S,I,E):
    """Deterministic pair of most active distinct old owners in current events."""
    from collections import Counter
    active=Counter(i for e in E if anchor_pattern(S,e,I,len(I)) is not None
                   for i in e[0] if i<len(I))
    return tuple(sorted(active,key=lambda i:(-active[i],i))[:2])
