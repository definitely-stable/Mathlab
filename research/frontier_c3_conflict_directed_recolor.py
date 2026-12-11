"""Exact bounded minimum-Hamming repair by literal conflict witnesses.

No old event universe is assumed complete: a full exact verifier supplies
old-only witnesses on demand. A complete anchored census supplies the
objective witnesses. A failed budget never proves infeasibility.
"""
from subprocess import TimeoutExpired

from frontier_c3_guarded_recoloring import (P, anchor_pattern, geo, counts, digest,
    verify_old, VERIFY_CAPS, score)
from frontier_c3_anchored_motif_census import census
from frontier_c3_exceptional_mass import signs
from frontier_c3_conditional_flow import literal_final
from frontier_c3_incremental import assignment_text
from frontier_c3_w38_verifier import native as verify
from frontier_c3_forbidden_spectrum import spectrum
from frontier_c3_marginal_geometry import geometry_bounds

MAX_RADIUS=4
MAX_NODES=20_000
MAX_CALLS=64
MAX_PLANNED=600_000_000
MAX_EVAL=50_000_000
MAX_EVENTS=200_000


class Limit(Exception):
    pass


def search(I,domains,forced,oracle,*,radius_cap=MAX_RADIUS,node_cap=MAX_NODES):
    """Generic conflict-directed search; oracle must give a sound necessary
    repair set for each rejected complete assignment. Domains contain the
    incumbent value for non-forced owners; other owners are immutable.

    A chosen changed owner is locked within a branch. No candidate is
    published on UNKNOWN. Minimality is cardinality only, not lex optimum.
    """
    I=tuple(I);D={i:tuple(sorted(v)) for i,v in domains.items()};F=dict(forced)
    if (any(type(v) is not int or not 0<=v<51 for v in I)
            or any(type(i) is not int or not 0<=i<len(I) or not v or len(set(v))!=len(v)
            or any(type(j) is not int or not 0<=j<51 for j in v)
            or (i not in F and I[i] not in v) for i,v in D.items())
            or any(type(i) is not int or type(j) is not int or i not in D or j not in D[i]
                   for i,j in F.items())
            or type(radius_cap) is not int or not 0<=radius_cap<=MAX_RADIUS
            or type(node_cap) is not int or not 0<=node_cap<=MAX_NODES):
        raise ValueError("invalid bounded repair domain")
    root=tuple(sorted((i,v) for i,v in F.items() if v!=I[i]))
    A=list(I)
    for i,v in root:A[i]=v
    cache={};trace=[];rounds=[];nodes=0
    def dfs(state,radius,seen):
        nonlocal nodes
        if nodes>=node_cap:raise Limit("NODE_CAP")
        nodes+=1
        if state in seen:return None
        seen.add(state)
        if state not in cache:
            try:z=oracle(tuple(A))
            except TimeoutExpired:raise Limit("TIMEOUT_ORACLE")
            if z["status"]=="UNKNOWN":raise Limit(z.get("reason","ORACLE_CAP"))
            if z["status"] not in ("ACCEPT","REJECT"):
                raise ArithmeticError("invalid oracle status")
            if z["status"]=="REJECT":
                W=tuple(z["owners"])
                if not W or W!=tuple(sorted(set(W))) or any(type(i) is not int or not 0<=i<len(I) for i in W):
                    raise ArithmeticError("invalid necessary repair set")
            cache[state]=z;trace.append(dict(changes=state,**z))
        z=cache[state]
        if z["status"]=="ACCEPT":return state
        if len(state)==radius:return None
        locked=set(F)|{i for i,_ in state}
        for i in z["owners"]:
            if i in locked or i not in D:continue
            for v in D[i]:
                if v==I[i]:continue
                A[i]=v
                try:q=dfs(tuple(sorted(state+((i,v),))),radius,seen)
                finally:A[i]=I[i]
                if q is not None:return q
        return None
    def result(status,reason,**kw):
        return dict(status=status,reason=reason,initial_assignment=I,
                    domains=tuple(sorted(D.items())),forced=tuple(sorted(F.items())),
                    radius_cap=radius_cap,node_cap=node_cap,nodes=nodes,
                    rounds=rounds,trace=trace,assignment=None,min_changes=None,**kw)
    if len(root)>radius_cap:
        return result("NO_FEASIBLE","FORCED_DISTANCE",exhausted_through=radius_cap)
    for radius in range(len(root),radius_cap+1):
        before=nodes;seen=set()
        try:q=dfs(root,radius,seen)
        except Limit as e:
            rounds.append(dict(radius=radius,status="UNKNOWN",nodes=nodes-before))
            return result("UNKNOWN",str(e),exhausted_through=radius-1)
        rounds.append(dict(radius=radius,status="FOUND" if q is not None else "EXHAUSTED",
                           nodes=nodes-before))
        if q is not None:
            B=list(I)
            for i,v in q:B[i]=v
            out=result("COMPLETE","NONE",exhausted_through=radius-1,
                       changes=q,qualification="EXACT_MINIMUM_HAMMING_IN_DOMAIN")
            if len(q)!=radius:raise ArithmeticError("inconsistent minimum radius")
            out.update(assignment=tuple(B),min_changes=radius)
            return out
    return result("NO_FEASIBLE","RADIUS_EXHAUSTED",exhausted_through=radius_cap)


def anchored_row(S,E,A,mass_limit,forbidden_limit):
    """Exact row and a sound necessary repair set for violated thresholds.

    Each realized sign event contributes to exactly one palette bin.
    If mass exceeds M, at least one of any M+1 currently realized events
    must cease to be realized. If support exceeds F, at least one of
    F+1 distinct bins' representative events must cease to be realized
    at its current anchor value. Keeping all their old owners unchanged
    makes that impossible.
    """
    n=len(A);row=[0]*51;mass_examples=[];bin_examples={}
    for e in E:
        p=anchor_pattern(S,e,A,n)
        if p is None:continue
        row[p]+=1
        if len(mass_examples)<=mass_limit:mass_examples.append((e[0],e[1],p))
        bin_examples.setdefault(p,(e[0],e[1],p))
    if sum(row)>mass_limit:kind="MASS";w=mass_examples
    elif len(bin_examples)>forbidden_limit:
        kind="FORBIDDEN";w=list(bin_examples.values())[:forbidden_limit+1]
    else:return tuple(row),None
    owners=tuple(sorted({i for ids,s,p in w for i in ids if i!=n}))
    return tuple(row),dict(kind=kind,owners=owners,events=tuple(w))


def directed(program,verify_program,census_program,work,dim,split,S,I,domains,forced,
             *,mass_limit=0,forbidden_limit=0,radius_cap=MAX_RADIUS,node_cap=MAX_NODES,
             verify_cap=MAX_CALLS,planned_cap=MAX_PLANNED,eval_cap=MAX_EVAL,
             event_cap=MAX_EVENTS):
    S=tuple(map(tuple,S));I=tuple(I);n=len(I)
    geometry_bounds(dim,split,S)
    if (not 2<=n<=768 or dim>84 or len(S)!=n+1
            or any(type(x) is not int or not 0<=x<=cap for x,cap in
                   zip((mass_limit,forbidden_limit,verify_cap,planned_cap,eval_cap,event_cap),
                       (MAX_EVENTS,51,MAX_CALLS,MAX_PLANNED,MAX_EVAL,MAX_EVENTS)))):
        raise ValueError("bounded directed instance")
    assignment_text(I)
    initial=verify_old(verify_program,work,dim,S[:-1],I)
    q=census(census_program,dim,split,S,weighted=False)
    if q["status"]!="COMPLETE":
        return dict(status="UNKNOWN",reason="CENSUS",assignment=None,min_changes=None,initial=initial)
    if sum(3 if len(ids)==4 else 10 for ids in q["motifs"])>event_cap:
        return dict(status="UNKNOWN",reason="EVENT_CAP",assignment=None,min_changes=None,initial=initial)
    E=tuple((ids,s,0) for ids in q["motifs"] for s in signs(len(ids)))
    baseline=literal_final(S,E,I,n)
    calls=planned=evals=0
    full=sum(counts(n))
    def oracle(A):
        nonlocal calls,planned,evals
        if calls>=verify_cap or planned+full>planned_cap:
            return dict(status="UNKNOWN",reason="VERIFY_CAP")
        calls+=1;planned+=full
        z=verify(verify_program,geo(S[:-1],dim),A,work,**VERIFY_CAPS)
        if z["status"]=="UNKNOWN":return dict(status="UNKNOWN",reason=z["reason"])
        if z["status"]=="COLLISION":
            w=z["witness"]
            # Equal terms cancel. Changing a common owner cannot fix this equality.
            owners=tuple(sorted(set(w["left"])^set(w["right"])))
            return dict(status="REJECT",kind="OLD_COLLISION",owners=owners,witness=w,
                        checked=z["checked"])
        if z["status"]!="VERIFIED" or z["checked"]!=counts(n):
            raise ArithmeticError("unexpected full guard status")
        if evals+len(E)>eval_cap:return dict(status="UNKNOWN",reason="EVAL_CAP")
        evals+=len(E)
        row,conflict=anchored_row(S,E,A,mass_limit,forbidden_limit)
        if conflict is not None:return dict(status="REJECT",row=row,**conflict)
        return dict(status="ACCEPT",row=row,checked=z["checked"])
    result=search(I,domains,forced,oracle,radius_cap=radius_cap,node_cap=node_cap)
    result.update(initial=initial,source_sha256=digest(geo(S,dim)),baseline=baseline,
                  limits=dict(mass=mass_limit,forbidden=forbidden_limit,
                              verify_calls=verify_cap,planned_keys=planned_cap,
                              event_evals=eval_cap,events=event_cap),
                  ledger=dict(verify_calls=calls,planned_keys=planned,event_evals=evals,
                              events=len(E),census_work=q["charged_work"]))
    if result["status"]!="COMPLETE":return result
    A=result["assignment"];row=literal_final(S,E,A,n)
    if sum(row)>mass_limit or sum(v>0 for v in row)>forbidden_limit:
        raise ArithmeticError("invalid final threshold")
    final=verify_old(verify_program,work,dim,S[:-1],A)
    z=spectrum(program,dim,S,A,budget=200_000_000)
    if z["status"]!="COMPLETE":
        result.update(status="UNKNOWN",reason="FINAL_SPECTRUM",assignment=None,min_changes=None,
                      qualification=None)
        return result
    if tuple(sum(x) for x in z["counts"])!=row:
        raise ArithmeticError("independent anchored spectrum mismatch")
    result.update(final=final,final_row=row,final_score=score(row),allowed=z["allowed"])
    return result
