"""Exact conflict-directed bounded repair via certified partial assignments.

Changed owners are fixed along each branch; an actual surviving collision
directs branching only to as-yet unchanged mutable owners.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from math import comb
import json
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector
from frontier_c3_forbidden_spectrum import spectrum, compile_native
from frontier_c3_w38_verifier import native as full, compile_native as compile_full
from frontier_c3_joint_repair import geo, DOUBLE_D6, NONMINIMAL, NONMINIMAL_OLD

MAX_N=1062


def directed(program,dim,supports,indices,pattern,mutable=None,radius=2,
             domains=None,max_calls=1024,max_nodes=1024,budget=1_000_000_000,timeout=90):
    """Minimum exact repair in stated domain if search completes.

    Conditional on old certified input. At a node fixed changed values are
    never revised on that branch. Backtracking explores alternative values.
    Radius <=3. Unknown aborts rather than silently pruning a branch.
    """
    S=tuple(tuple(s) for s in supports); I=tuple(indices); n=len(I)
    M=tuple(range(n)) if mutable is None else tuple(mutable)
    if (type(dim) is not int or not 4<=dim<=84 or not 1<=n<5265
            or len(S)!=n+1 or len(set(map(frozenset,S)))!=len(S)
            or any(type(j) is not int or not 0<=j<51 for j in I)
            or type(pattern) is not int or not 0<=pattern<51
            or len(set(M))!=len(M) or any(type(v) is not int or not 0<=v<n for v in M)
            or type(radius) is not int or not 0<=radius<=3
            or type(max_calls) is not int or not 0<=max_calls<=20000
            or type(max_nodes) is not int or not 0<=max_nodes<=20000
            or type(budget) is not int or not 0<=budget<2**64
            or type(timeout) is not int or timeout<=0):
        raise ValueError("valid bounded fixed-pattern repair domain required")
    P=palette()
    for s in S: _vector(dim,s,P[0])
    raw={} if domains is None else dict(domains)
    if any(type(v) is not int or v not in M for v in raw):
        raise ValueError("domains only for mutable original IDs")
    V={}
    for v in M:
        a=tuple(raw.get(v,tuple(j for j in range(51) if j!=I[v])))
        if (len(set(a))!=len(a) or any(type(j) is not int or not 0<=j<51 or j==I[v] for j in a)):
            raise ValueError("invalid or unchanged domain value")
        V[v]=tuple(sorted(a))
    effective=frozenset(v for v in M if V[v])
    calls=nodes=0; ledger=[]; exhausted=[]; level_stats=[]
    class Stop(Exception): pass

    def result(status,reason=None,A=None,D=None):
        return dict(status=status,reason=reason,indices=A,changed=D,
                    minimum_radius=len(D) if status=="CONDITIONAL_FOUND" else None,
                    pattern=pattern,mutable=tuple(sorted(M)),domains=V,radius=radius,
                    calls=calls,nodes=nodes,exhausted_radii=tuple(exhausted),
                    lower_bound=(exhausted[-1]+1 if exhausted else 0),
                    levels=tuple(level_stats),ledger=tuple(ledger))

    def separate(C):
        # C is the map of actual, fixed changes. The unchanged old subfamily
        # is certified by heredity; append fixed new and then changed owners.
        nonlocal calls
        ids=tuple(i for i in range(n) if i not in C)
        A=tuple(I[i] for i in ids)
        for v,j in ((n,pattern),)+tuple(sorted(C.items())):
            if calls==max_calls:
                raise Stop("CALL_CAP")
            calls+=1
            try:
                q=spectrum(program,dim,tuple(S[i] for i in ids)+(S[v],),
                           A,budget=budget,timeout=timeout)
            except subprocess.TimeoutExpired:
                raise Stop("TIMEOUT")
            if q["status"]!="COMPLETE":
                raise Stop("ORACLE_BUDGET")
            if j in q["allowed"]:
                ids=ids+(v,); A=A+(j,); continue
            l,r=q["witnesses"][j]; mapping=ids+(v,)
            if any(type(i) is not int or not 0<=i<len(mapping) for i in l+r):
                raise ArithmeticError("invalid local witness IDs")
            L=tuple(sorted(mapping[i] for i in l)); R=tuple(sorted(mapping[i] for i in r))
            if (len(L)!=len(R) or len(L) not in (2,3) or len(set(L+R))!=2*len(L)
                    or v not in R or v in L):
                raise ArithmeticError("invalid original witness IDs")
            def col(i): return _vector(dim,S[i],P[pattern if i==n else C.get(i,I[i])])
            X={i:col(i) for i in L+R}
            if any((sum(X[i][c] for i in L)-sum(X[i][c] for i in R))%5 for c in range(dim)):
                raise ArithmeticError("invalid original GF5 witness")
            # All changed owners and the new owner are fixed on this branch.
            E=tuple(sorted((set(L+R)&effective)-C.keys()))
            if len(E)>5:
                raise ArithmeticError("rank-five branch bound")
            return dict(owner=v,value=j,witness=(L,R),branch=E)
        return None

    def visit(C,limit,seen):
        nonlocal nodes
        key=tuple(sorted(C.items()))
        if key in seen:
            return None
        if nodes==max_nodes:
            raise Stop("NODE_CAP")
        seen.add(key);nodes+=1
        row=dict(limit=limit,changes=key);ledger.append(row)
        try:
            w=separate(C)
        except Stop as e:
            row.update(status="UNKNOWN",reason=str(e));raise
        if w is None:
            row["status"]="ALLOWED"
            A=tuple(C.get(i,I[i]) for i in range(n))+(pattern,)
            return A,tuple(sorted(C))
        row.update(status="FORBIDDEN",**w)
        if len(C)==limit or not w["branch"]:
            return None
        # Any solution extending the fixed decisions must change at least
        # one currently unchanged mutable owner in this literal equality.
        for v in sorted(w["branch"],key=lambda x:(len(V[x]),x)):
            for j in V[v]:
                out=visit(C|{v:j},limit,seen)
                if out is not None:
                    return out
        return None

    for limit in range(radius+1):
        a,b=nodes,calls
        try:
            z=visit({},limit,set())
        except Stop as e:
            level_stats.append(dict(radius=limit,nodes=nodes-a,calls=calls-b,status="UNKNOWN"))
            return result("UNKNOWN",str(e))
        level_stats.append(dict(radius=limit,nodes=nodes-a,calls=calls-b,
                                status="FOUND" if z is not None else "EXHAUSTED"))
        if z is not None:
            A,D=z
            actual=tuple(i for i in range(n) if A[i]!=I[i])
            if actual!=D or len(D)!=limit or A[-1]!=pattern or any(A[v] not in V[v] for v in D):
                raise ArithmeticError("minimum or domain mismatch")
            return result("CONDITIONAL_FOUND",A=A,D=D)
        exhausted.append(limit)
    return result("NO_REPAIR","EXHAUSTED_FIXED_DOMAIN")


def verify(oracle,geometry,indices,directory,timeout=180):
    n=len(indices)
    z=full(oracle,geometry,indices,directory,h=4,bucket_cap=500_000,
           sum_cap=200_000_000,pair_cap=comb(MAX_N,2),plan_cap=625*MAX_N,timeout=timeout)
    if z["status"]!="VERIFIED" or z["checked"]!=tuple(comb(n,k) for k in (1,2,3)):
        raise ArithmeticError("full independent certificate required: "+z["status"])
    return z["checked"]


def qualified(program,oracle,geometry,indices,pattern,directory,**kw):
    lines=geometry.splitlines();n,d=map(int,lines[0].split())
    S=tuple(tuple(map(int,s.split())) for s in lines[1:]);I=tuple(indices)
    if len(S)!=n or len(I)+1!=n or n>MAX_N:
        raise ValueError("bounded one-new-owner geometry required")
    before=verify(oracle,geo(S[:-1],d),I,directory)
    z=directed(program,d,S,I,pattern,**kw)
    if z["status"]=="CONDITIONAL_FOUND":
        A=z["indices"]; D=tuple(i for i in range(n-1) if A[i]!=I[i])
        if (len(A)!=n or D!=z["changed"] or len(D)>z["radius"]
                or not set(D)<=set(z["mutable"]) or A[-1]!=pattern
                or any(A[v] not in z["domains"][v] for v in D)):
            raise ArithmeticError("repair domain mismatch")
        z["checked"]=verify(oracle,geometry,A,directory)
        z["status"]="VERIFIED_REPAIR"
    z["old_checked"]=before
    return z


def triple_d6():
    # Three disjoint private blocks; the three trades share only new owner.
    S=[]
    for b in (4,12,20):
        S.extend(((b,b+1,b+2,b+3),(b+4,b+5,b+6,b+7),
                  (0,1,b,b+4),(2,b+1,b+2,b+5),(3,b+3,b+6,b+7)))
    return tuple(S)+((0,1,2,3),)


def demo(work):
    exe=compile_native(work);oracle=compile_full(work)
    a=qualified(exe,oracle,geo(DOUBLE_D6,20),(0,)*10,0,work,
                radius=2,mutable=(0,5),domains={0:(1,),5:(1,)})
    b=qualified(exe,oracle,geo(NONMINIMAL,12),NONMINIMAL_OLD,0,work,
                radius=2,mutable=(0,3),domains={0:(1,),3:(1,)})
    T=triple_d6(); M=(0,5,10)
    c=qualified(exe,oracle,geo(T,28),(0,)*15,0,work,
                radius=3,mutable=M,domains={v:(1,) for v in M})
    if any(z["status"]!="VERIFIED_REPAIR" or z["minimum_radius"]!=k
           for z,k in ((a,2),(b,2),(c,3))):
        raise ArithmeticError("directed repair controls failed")
    return dict(double_d6=a,nonminimal=b,triple_d6=c)


if __name__=="__main__":
    with TemporaryDirectory() as work:
        print(json.dumps(demo(work),sort_keys=True))
