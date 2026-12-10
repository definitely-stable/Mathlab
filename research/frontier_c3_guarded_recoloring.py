"""Guarded coordinate recoloring of a certified GF5 prefix.

The exact anchored objective is not a certificate of old uniqueness.
Each committed move is separately guarded by a complete exact reinsert
query on the unchanged other owners. Initial and final full verifications
are mandatory. An incomplete guard cannot commit a move.
"""
from collections import Counter
from hashlib import sha256
from math import comb
from subprocess import TimeoutExpired

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector, assignment_text
from frontier_c3_anchored_motif_census import census
from frontier_c3_conditional_flow import universe, literal_final
from frontier_c3_multi_pivot import native as query
from frontier_c3_w38_verifier import native as verify

P=palette()
P_INDEX={p:j for j,p in enumerate(P)}
MAX_OLD=768
MAX_QUERIES=64
MAX_WORK=200_000_000
MAX_EVAL=50_000_000
VERIFY_CAPS=dict(h=4,bucket_cap=125_000,sum_cap=76_000_000,
                 pair_cap=300_000,plan_cap=500_000)


def digest(s):
    return sha256(s.encode("ascii")).hexdigest()


def geo(S,d):
    return f"{len(S)} {d}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)


def counts(n):
    return tuple(comb(n,k) for k in (1,2,3))


def score(row):
    # First minimize total number of disjoint signed collisions over all
    # 51 values, then the number of forbidden anchor values. No probability
    # claim conditional on a uniform distribution over certified assignments.
    return sum(row),sum(v>0 for v in row)


def verify_old(program,work,dim,S,I):
    z=verify(program,geo(S,dim),I,work,**VERIFY_CAPS)
    if z["status"]!="VERIFIED" or z["checked"]!=counts(len(I)):
        raise ArithmeticError("old assignment not fully verified")
    return dict(status=z["status"],checked=z["checked"],summary=z["summary"],
                source_sha256=digest(geo(S,dim)),assignment_sha256=digest(assignment_text(I)))


def anchor_pattern(S,event,I,leave,pivot=-1,value=-1):
    """Literal unique anchor value realizing this signed event, or None."""
    ids,signs,_=event
    residue={}
    sg=1 if ids.index(leave) in signs else -1
    for j,i in enumerate(ids):
        if i==leave:continue
        eps=1 if j in signs else -1
        for c,v in zip(S[i],P[value if i==pivot else I[i]]):
            residue[c]=(residue.get(c,0)+eps*v)%5
    if any(v for c,v in residue.items() if c not in S[leave]):return None
    return P_INDEX.get(tuple((-sg*residue.get(c,0))%5 for c in S[leave]))


def conditional_rows(S,events,I,pivot,base,values):
    """Exact local all-value rows, leaving the anchor free.

    Unaffected event contributions are unchanged; subtract only affected
    current contributions. A nonzero residual outside the anchor and
    pivot cannot be repaired. Outside-anchor pivot slots force exact
    palette digits; remaining candidates are evaluated literally.
    """
    leave=len(I);V=tuple(values)
    if (type(pivot) is not int or not 0<=pivot<leave or not V
            or len(set(V))!=len(V) or any(type(v) is not int or not 0<=v<51 for v in V)
            or len(base)!=51 or any(type(x) is not int or x<0 for x in base)):
        raise ValueError("invalid conditional row input")
    rest=list(base);affected=[];target=set(S[leave]);support=S[pivot]
    for event in events:
        ids,signs,_=event
        if pivot not in ids:continue
        old=anchor_pattern(S,event,I,leave)
        if old is not None:rest[old]-=1
        r={}
        for j,i in enumerate(ids):
            if i in (pivot,leave):continue
            sg=1 if j in signs else -1
            for c,a in zip(S[i],P[I[i]]):r[c]=(r.get(c,0)+sg*a)%5
        sp=1 if ids.index(pivot) in signs else -1
        sa=1 if ids.index(leave) in signs else -1
        if any(a for c,a in r.items() if c not in target and c not in support):continue
        required=tuple((j,(-sp*r.get(c,0))%5) for j,c in enumerate(support) if c not in target)
        if any(a==0 for _,a in required):continue
        affected.append((r,sp,sa,required))
    if min(rest)<0:raise ArithmeticError("negative unaffected mass")
    out={}
    for v in V:
        row=rest.copy()
        p=P[v]
        for r,sp,sa,required in affected:
            if any(p[j]!=a for j,a in required):continue
            a=tuple((-sa*(r.get(c,0)+sp*(p[support.index(c)] if c in support else 0)))%5
                    for c in S[leave])
            if a in P_INDEX:row[P_INDEX[a]]+=1
        out[v]=tuple(row)
    if I[pivot] in out and out[I[pivot]]!=tuple(base):
        raise ArithmeticError("current conditional row mismatch")
    return out


def guarded(program,verify_program,census_program,work,dim,split,S,I,*,
            proposals=None,sweeps=4,query_cap=MAX_QUERIES,work_cap=MAX_WORK,
            eval_cap=MAX_EVAL):
    """Complete finite guarded experiment, not a local/global optimum theorem.

    proposals=None: choose up to sweeps distinct active old owners, consider
    strict score improvements in exact order. Otherwise attempt each
    (owner,new_value) in the given order; ties allowed for proposal replay.
    Never accept a worse anchored score. Budget exhaustion returns an
    independently reverified incumbent, explicitly INCOMPLETE.
    """
    S=tuple(tuple(s) for s in S);I=tuple(I);n=len(I)
    if (not 1<=n<=MAX_OLD or len(S)!=n+1 or type(sweeps) is not int or not 0<=sweeps<=8
            or any(type(x) is not int or not 0<=x<=cap
                   for x,cap in zip((query_cap,work_cap,eval_cap),(MAX_QUERIES,MAX_WORK,MAX_EVAL)))
            or len(set(map(frozenset,S)))!=len(S) or type(dim) is not int or not 4<=dim<=84
            or type(split) is not int or not 2<=split<=dim-2
            or any(not (s[0]<split and s[1]<split<=s[2] and split<=s[3]) for s in S)):
        raise ValueError("bounded typed anchored instance required")
    for s in S:_vector(dim,s,P[0])
    assignment_text(I)
    proposals=None if proposals is None else tuple(tuple(x) for x in proposals)
    if proposals is not None and (len(proposals)>MAX_QUERIES
            or any(len(x)!=2 or type(x[0]) is not int or not 0<=x[0]<n
                   or type(x[1]) is not int or not 0<=x[1]<51 for x in proposals)
            or len({x[0] for x in proposals})!=len(proposals)):
        raise ValueError("distinct bounded proposal owners required")
    initial=verify_old(verify_program,work,dim,S[:-1],I)
    q=census(census_program,dim,split,S)
    if q["status"]!="COMPLETE":
        return dict(status="INCOMPLETE",reason="CENSUS_CAP",initial=initial,
                    assignment=I,qualification=None)
    # Count before expanding the signed universe; no partial objective.
    if sum(3 if len(ids)==4 else 10 for ids in q["motifs"])>200_000:
        return dict(status="INCOMPLETE",reason="EVENT_CAP",initial=initial,
                    assignment=I,qualification=None)
    events=universe(q)
    # Complete connected no-singleton census includes all disjoint actual
    # 2v2/3v3 collisions containing the anchor. Zero weight events are
    # harmless; retain the complete supplied event universe.
    A=list(I);row=literal_final(S,events,A,n);first=row
    queries=used=evals=0;steps=[];visited=set();reason="NONE"
    for turn in range(len(proposals) if proposals is not None else sweeps):
        if proposals is None:
            # Charge literal full pass including events with zero mass.
            if evals+len(events)>eval_cap:reason="EVAL_CAP";break
            evals+=len(events)
            active=Counter(i for e in events if anchor_pattern(S,e,A,n) is not None
                           for i in e[0] if i!=n and i not in visited)
            if not active:break
            owner=min(active,key=lambda i:(-active[i],i))
            values=tuple(range(51))
        else:
            owner,value=proposals[turn]
            values=tuple(dict.fromkeys((A[owner],value)))
        visited.add(owner)
        incident=sum(owner in e[0] for e in events)
        # Conservative count of literal event/candidate evaluations, not
        # Python operations, index setup, or wall time. Check before work.
        charge=2*len(events)+incident*(2+len(values))
        if evals+charge>eval_cap:reason="EVAL_CAP";break
        evals+=charge
        rows=conditional_rows(S,events,A,owner,row,values)
        before=A[owner];prev=row
        ordered=sorted((v for v in values if v!=before and
                        (score(rows[v])<score(row) or
                         (proposals is not None and score(rows[v])==score(row)))),
                       key=lambda v:(score(rows[v]),v))
        attempts=[];decision="NO_IMPROVEMENT" if proposals is None else "OBJECTIVE_REJECT"
        if proposals is not None and len(values)==1:decision="UNCHANGED"
        for v in ordered:
            if queries==query_cap:reason="QUERY_CAP";break
            if used==work_cap:reason="WORK_CAP";break
            # Reorder only the oracle view. The actual original IDs and
            # supports remain fixed; the other owners form a certified
            # subset of the current assignment by heredity.
            others=tuple(i for i in range(n) if i!=owner)
            T=tuple(S[i] for i in others)+(S[owner],)
            B=tuple(A[i] for i in others)
            queries+=1
            try:
                z=query(program,dim,split,T,prefix=B,pattern=v,
                        budget=work_cap-used,timeout=180)
            except TimeoutExpired:
                reason="TIMEOUT_GUARD";break
            used+=z["work"]
            attempts.append(dict(value=v,status=z["status"],allowed=z["allowed"],
                                 work=z["work"],targets=z["targets"],pair_gate=z["pair_gate"]))
            if z["status"]!="COMPLETE":
                reason="WORK_CAP";break
            if z["allowed"]:
                if z["targets"]!=comb(n-1,2) or z["pair_gate"]!=n-1:
                    raise ArithmeticError("incomplete accepted reinsert query")
                A[owner]=v;row=rows[v]
                if row!=literal_final(S,events,A,n):
                    raise ArithmeticError("independent terminal row mismatch")
                decision="ACCEPTED";break
            decision="GUARD_REJECT"
        steps.append(dict(owner=owner,before=before,after=A[owner],decision=decision,
                          before_score=score(prev),after_score=score(row),
                          row_before=prev,row_after=row,attempts=attempts))
        if reason!="NONE":break
    final=verify_old(verify_program,work,dim,S[:-1],A)
    if row!=literal_final(S,events,A,n) or score(row)>score(first):
        raise ArithmeticError("invalid final objective")
    return dict(status="COMPLETE" if reason=="NONE" else "INCOMPLETE",reason=reason,
                qualification="GUARDED_OLD_VERIFIED_ANCHORED_EXACT",
                initial=initial,final=final,assignment=tuple(A),initial_assignment=I,
                anchor_source_sha256=digest(geo(S,dim)),initial_row=first,final_row=row,
                initial_score=score(first),final_score=score(row),steps=steps,
                census=dict(motifs=len(q["motifs"]),events=len(events),
                            work=q["charged_work"],orbits=q["orbits"]),
                queries=queries,work=used,event_eval_bound=evals,
                caps=dict(queries=query_cap,work=work_cap,event_evals=eval_cap),
                allowed=tuple(j for j,v in enumerate(row) if not v))
