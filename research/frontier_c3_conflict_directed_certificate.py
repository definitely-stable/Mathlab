"""Independent lower-bound proof checker, no search or spectral calls.

A negative round is a finite DAG of actual GF5 witnesses. This verifies
minimality relative to the receipt's exact domain and target, not the
positive solution's full uniqueness (separate #880/#884 gates).
"""
from hashlib import sha256
from frontier_c3_conflict_palette import palette
from frontier_c3_marginal_geometry import geometry_bounds

P=palette()


def need(ok):
    if not ok:raise ArithmeticError("invalid minimum-change certificate")


def audit(dim,split,S,I,q):
    S=tuple(map(tuple,S));I=tuple(I);n=len(I)
    geometry_bounds(dim,split,S)
    need(len(S)==n+1 and tuple(q["initial_assignment"])==I)
    text=f"{len(S)} {dim}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)
    need(q["source_sha256"]==sha256(text.encode("ascii")).hexdigest())
    need(q["status"] in ("COMPLETE","NO_FEASIBLE"))
    D={i:tuple(V) for i,V in q["domains"]};F=dict(q["forced"])
    T=set(q["target"]);max_changes=q["max_changes"]
    need(len(D)==len(q["domains"]) and len(F)==len(q["forced"]) and len(T)==len(q["target"]))
    need(all(type(i) is int and 0<=i<n and V==tuple(sorted(set(V))) and V and
             all(type(v) is int and 0<=v<51 and v!=I[i] for v in V) for i,V in D.items()))
    need(all(i in D and v in D[i] for i,v in F.items()) and all(type(p) is int and 0<=p<51 for p in T))
    need(type(max_changes) is int and len(F)<=max_changes<=4)
    root=tuple(sorted(F.items()))
    complete=q["status"]=="COMPLETE"
    last=q["minimum_changes"] if complete else max_changes
    need(type(last) is int and len(F)<=last<=max_changes)
    if complete:
        A=tuple(q["assignment"])
        need(len(A)==n)
        solution=tuple((i,v) for i,v in enumerate(A) if v!=I[i])
        need(len(solution)==last)
    else:
        need(q["assignment"] is None and q["minimum_changes"] is None)
        solution=None
    need(tuple(x["bound"] for x in q["rounds"])==tuple(range(len(F),last+1)))
    need(len(q["trace"])==q["nodes"])
    by_round={}
    witness_checks=0

    def state(raw,bound):
        C=tuple(map(tuple,raw));M=dict(C)
        need(C==tuple(sorted(M.items())) and len(C)<=bound and
             all(i in D and v in D[i] for i,v in C) and all(M.get(i)==v for i,v in F.items()))
        return C,M

    def verify_witness(raw,M):
        nonlocal witness_checks
        a,b,p=raw;a=tuple(a);b=tuple(b)
        need(len(a) in (2,3) and len(a)==len(b) and a==tuple(sorted(set(a))) and
             b==tuple(sorted(set(b))) and a<b and not set(a)&set(b) and
             all(type(i) is int and 0<=i<=n for i in a+b))
        need((p==-1 and n not in a+b) or (p in T and n in a+b))
        def vec(ids):
            z=[0]*dim
            for i in ids:
                for c,v in zip(S[i],P[p if i==n else M.get(i,I[i])]):z[c]=(z[c]+v)%5
            return z
        need(vec(a)==vec(b))
        witness_checks+=1
        return tuple(sorted(i for i in a+b if i<n and i in D and i not in M))

    for row in q["trace"]:
        b=row["bound"];need(type(b) is int and len(F)<=b<=last)
        C,M=state(row["changes"],b)
        table=by_round.setdefault(b,{})
        need(C not in table)
        d=row["decision"];children=()
        if d=="SOLUTION":
            need(complete and b==last and C==solution)
        else:
            need(d in ("LOCKED_WITNESS","PACKING_PRUNE","BRANCH"))
            R=verify_witness(row["witness"],M)
            need(tuple(row["owners"])==R)
            occupied=set()
            for R2,w in row["packing"]:
                U=verify_witness(w,M)
                need(U and tuple(R2)==U and not occupied.intersection(U))
                occupied.update(U)
            lower=len(C)+len(row["packing"])
            if d=="LOCKED_WITNESS":need(not R)
            elif d=="PACKING_PRUNE":need(bool(R) and lower>b)
            else:
                need(bool(R) and lower<=b and len(C)<b)
                options=tuple((i,tuple(V)) for i,V in row["alternatives"])
                need(options==tuple((i,D[i]) for i in R))
                children=tuple(tuple(sorted(C+((i,v),))) for i,V in options for v in V)
        table[C]=(d,children)
    exhausted=solved=branches=prunes=0
    for rr in q["rounds"]:
        b=rr["bound"];table=by_round.get(b,{})
        found=complete and b==last
        need(rr["result"]==("FOUND" if found else "EXHAUSTED") and rr["nodes"]==len(table) and root in table)
        seen=set();todo=[root];wins=0
        while todo:
            C=todo.pop()
            if C in seen:continue
            seen.add(C);d,children=table[C]
            if d=="SOLUTION":wins+=1
            if d=="BRANCH":
                branches+=1
                if not found:need(all(child in table for child in children))
                todo.extend(child for child in children if child in table)
            elif d!="SOLUTION":prunes+=1
        need(seen==set(table) and wins==int(found))
        exhausted+=not found;solved+=found
    return dict(status="VALID_LOWER_BOUND",exhausted_rounds=exhausted,found_rounds=solved,
                nodes=q["nodes"],branches=branches,prunes=prunes,witness_checks=witness_checks)
