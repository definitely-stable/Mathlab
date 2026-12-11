"""Exact bounded minimum-change repair by literal collision witnesses.

Optional owners may keep their baseline or take one listed replacement.
Forced replacements and each branch's changed values never change again.
All old checks use certified-prefix deletion/reinsertion; no equality
oracle is invoked on a known-invalid prefix.
"""
from collections import defaultdict
from subprocess import TimeoutExpired

from frontier_c3_guarded_recoloring import P, verify_old, anchor_pattern, geo, digest
from frontier_c3_anchored_motif_census import census
from frontier_c3_exceptional_mass import signs
from frontier_c3_forbidden_spectrum import spectrum
from frontier_c3_conditional_flow import literal_final
from frontier_c3_marginal_geometry import geometry_bounds


class Limit(Exception):
    pass


def witness(left,right,pattern=-1):
    """Canonical unordered balanced signed witness, anchor pattern or -1."""
    a,b=sorted((tuple(sorted(left)),tuple(sorted(right))))
    if (len(a) not in (2,3) or len(a)!=len(b) or len(set(a+b))!=2*len(a)):
        raise ArithmeticError("non-disjoint witness")
    return a,b,pattern


def live(S,A,w):
    """Independent literal sparse GF5 equality, including free-anchor value."""
    a,b,p=w;n=len(A)
    if (p==-1 and n in a+b) or (p!=-1 and n not in a+b):
        raise ArithmeticError("witness scope")
    r=defaultdict(int)
    for sign,ids in ((1,a),(-1,b)):
        for i in ids:
            for c,x in zip(S[i],P[p if i==n else A[i]]):
                r[c]=(r[c]+sign*x)%5
    return not any(r.values())


def residual_sets(witnesses,changed,domains,n):
    """Deduplicate residual owner sets, retaining a literal representative."""
    out={}
    for w in sorted(set(witnesses)):
        a,b,p=w
        R=tuple(sorted(i for i in a+b if i<n and i not in changed and domains.get(i)))
        out.setdefault(R,w)
    return tuple(sorted(out.items(),key=lambda x:(len(x[0]),x[0])))


def disjoint_packing(rows):
    """A verifiable lower bound, not a maximum-packing claim."""
    used=set();pack=[]
    for R,w in rows:
        if R and not used.intersection(R):
            used.update(R);pack.append((R,w))
    return tuple(pack)


def repair(program,verify_program,census_program,work,dim,split,S,I,domains,*,
           forced=None,target=tuple(range(51)),max_changes=4,node_cap=20_000,
           query_cap=128,work_cap=200_000_000,eval_cap=50_000_000,
           event_cap=200_000,timeout=180):
    """Exact minimum Hamming distance within supplied replacements and target.

    COMPLETE: smallest number of changes, not lexicographic optimum among
    all minimizers. NO_FEASIBLE: exhaustive through max_changes only.
    UNKNOWN: no candidate or optimum. Original certified assignment immutable.
    Guard/census/terminal verification are independent of cached witnesses.
    """
    S=tuple(map(tuple,S));I=tuple(I);n=len(I)
    geometry_bounds(dim,split,S)
    if not 1<=n<=768 or dim>84 or len(S)!=n+1 or any(type(x) is not int or not 0<=x<51 for x in I):
        raise ValueError("bounded certified prefix")
    D={i:tuple(sorted(set(V))) for i,V in domains.items()}
    F=dict(forced or {});target=tuple(sorted(set(target)))
    if (any(type(i) is not int or not 0<=i<n or not V or
            any(type(v) is not int or not 0<=v<51 or v==I[i] for v in V) for i,V in D.items())
            or any(type(i) is not int or i not in D or type(v) is not int or v not in D[i] for i,v in F.items())
            or any(type(p) is not int or not 0<=p<51 for p in target)
            or type(max_changes) is not int or not len(F)<=max_changes<=4
            or any(type(v) is not int or not 0<=v<=cap for v,cap in
                   zip((node_cap,query_cap,work_cap,eval_cap,event_cap),
                       (20_000,128,200_000_000,50_000_000,200_000)))):
        raise ValueError("bounded replacement domains")
    initial=verify_old(verify_program,work,dim,S[:-1],I)
    nodes=queries=used=evals=cache_hits=0;trace=[];rounds=[]
    pool=set();stage_cache={}
    def receipt(status,reason):
        return dict(status=status,reason=reason,initial=initial,initial_assignment=I,
                    source_sha256=digest(geo(S,dim)),domains=tuple(sorted(D.items())),
                    forced=tuple(sorted(F.items())),target=target,max_changes=max_changes,
                    nodes=nodes,queries=queries,guard_work=used,event_evals=evals,
                    stage_cache_hits=cache_hits,rounds=tuple(rounds),trace=tuple(trace),
                    assignment=None,minimum_changes=None)
    def charge(k):
        nonlocal evals
        if evals+k>eval_cap:raise Limit("EVAL_CAP")
        evals+=k
    try:
        try:q=census(census_program,dim,split,S,weighted=False,timeout=timeout)
        except TimeoutExpired:raise Limit("CENSUS_TIMEOUT")
        if q["status"]!="COMPLETE":raise Limit("CENSUS_CAP")
        size=sum(3 if len(ids)==4 else 10 for ids in q["motifs"])
        if size>event_cap:raise Limit("EVENT_CAP")
        E=tuple((ids,s,0) for ids in q["motifs"] for s in signs(len(ids)))
        incident=defaultdict(list);baseline={};row0=[0]*51;T=set(target)
        charge(len(E))
        for j,e in enumerate(E):
            for i in e[0][:-1]:incident[i].append(j)
            p=anchor_pattern(S,e,I,n)
            if p is not None:
                row0[p]+=1
                if p in T:baseline[j]=p

        def anchor_witnesses(A,C):
            affected=set(j for i in C for j in incident[i])
            charge(len(affected)+len(baseline))
            current={j:p for j,p in baseline.items() if j not in affected}
            for j in affected:
                p=anchor_pattern(S,E[j],A,n)
                if p in T:current[j]=p
            out=[]
            for j,p in sorted(current.items()):
                ids,s,_=E[j]
                w=witness((ids[i] for i in s),(i for k,i in enumerate(ids) if k not in s),p)
                if not live(S,A,w):raise ArithmeticError("anchor witness")
                out.append(w)
            return out

        def old_witness(A,C):
            """Reinsert changed owners into hereditary certified complement."""
            nonlocal queries,used,cache_hits
            order=tuple(sorted(F))+tuple(sorted(set(C)-set(F)))
            rest=tuple(i for i in range(n) if i not in C)
            prefix=rest
            for i in order:
                key=(prefix,tuple(A[j] for j in prefix),i)
                if key in stage_cache:
                    z=stage_cache[key];cache_hits+=1
                else:
                    if queries>=query_cap or used>=work_cap:raise Limit("GUARD_CAP")
                    queries+=1
                    try:z=spectrum(program,dim,tuple(S[j] for j in prefix+(i,)),
                                   tuple(A[j] for j in prefix),budget=work_cap-used,timeout=timeout)
                    except TimeoutExpired:raise Limit("GUARD_TIMEOUT")
                    if z["status"]!="COMPLETE":raise Limit("GUARD_WORK_CAP")
                    used+=z["posting_visits"]+z["fibre_rows"]
                    stage_cache[key]=z
                if A[i] not in z["allowed"]:
                    a,b=z["witnesses"][A[i]];ids=prefix+(i,)
                    w=witness((ids[j] for j in a),(ids[j] for j in b))
                    if i not in w[0]+w[1] or not live(S,A,w):
                        raise ArithmeticError("mapped old witness")
                    pool.add(w)
                    return w
                prefix+=(i,)
            if len(prefix)!=n:raise ArithmeticError("guard coverage")
            return None

        def visit(C,bound,seen):
            nonlocal nodes
            key=tuple(sorted(C.items()))
            if key in seen:return None
            if nodes>=node_cap:raise Limit("NODE_CAP")
            nodes+=1;seen.add(key)
            A=list(I)
            for i,v in key:A[i]=v
            A=tuple(A)
            charge(len(pool))
            W=[w for w in pool if live(S,A,w)]
            W.extend(anchor_witnesses(A,C))
            if not W:
                w=old_witness(A,C)
                if w is None:
                    trace.append(dict(bound=bound,changes=key,decision="SOLUTION"))
                    return A
                W.append(w)
            rows=residual_sets(W,C,D,n)
            R,w=rows[0]
            pack=disjoint_packing(rows)
            record=dict(bound=bound,changes=key,witness=w,owners=R,packing=pack)
            if not R:
                trace.append(dict(record,decision="LOCKED_WITNESS"));return None
            if len(C)+len(pack)>bound:
                trace.append(dict(record,decision="PACKING_PRUNE"));return None
            trace.append(dict(record,decision="BRANCH",
                              alternatives=tuple((i,D[i]) for i in R)))
            for i in R:
                for v in D[i]:
                    B=dict(C);B[i]=v
                    ans=visit(B,bound,seen)
                    if ans is not None:return ans
            return None

        for bound in range(len(F),max_changes+1):
            start=nodes;seen=set();A=visit(F,bound,seen)
            rounds.append(dict(bound=bound,nodes=nodes-start,
                               result="FOUND" if A is not None else "EXHAUSTED"))
            if A is None:continue
            k=sum(a!=b for a,b in zip(A,I))
            if k!=bound:raise ArithmeticError("iterative minimum")
            # Full independent old check and final spectrum on certified A.
            final=verify_old(verify_program,work,dim,S[:-1],A)
            charge(len(E))
            row=literal_final(S,E,A,n)
            z=spectrum(program,dim,S,A,budget=200_000_000,timeout=timeout)
            if z["status"]!="COMPLETE":raise Limit("FINAL_SPECTRUM")
            if tuple(sum(x) for x in z["counts"])!=row or any(row[p] for p in target):
                raise ArithmeticError("final spectrum disagreement")
            return dict(receipt("COMPLETE","NONE"),qualification="EXACT_MINIMUM_CHANGE_REPAIR",
                        assignment=A,minimum_changes=k,final=final,initial_row=tuple(row0),
                        final_row=row,allowed=z["allowed"],event_count=len(E),
                        final_counts=z["counts"],learned_witnesses=tuple(sorted(pool)))
        return dict(receipt("NO_FEASIBLE","EXHAUSTED_BOUND"),event_count=len(E),
                    learned_witnesses=tuple(sorted(pool)))
    except Limit as e:return receipt("UNKNOWN",str(e))
    except TimeoutExpired:return receipt("UNKNOWN","TIMEOUT")
