"""Exact bounded joint repair with restricted domains and complete supersets.

Conditional search uses #889 deletion transversals, then exact sequential
reinsertion. No deletion-only certificate is promoted to a repair.
"""
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector
from frontier_c3_forbidden_spectrum import spectrum, compile_native
from frontier_c3_transversal import (transversals, verify_assignment, DOUBLE_D6,
                                     compile_full)


def supersets(minimal_sets, mutable, radius):
    """Unique feasible change sets, in nondecreasing cardinality."""
    M=tuple(sorted(mutable))
    F=tuple(sorted(tuple(sorted(D)) for D in minimal_sets))
    seen=set()
    for k in range(radius+1):
        for D in F:
            if len(D)>k:
                continue
            for extra in combinations(tuple(v for v in M if v not in D),k-len(D)):
                E=tuple(sorted(D+extra))
                if E not in seen:
                    seen.add(E)
                    yield E


def joint(program,dim,supports,indices,pattern,mutable=None,radius=2,
          domains=None,max_calls=512,max_sets=512,budget=1_000_000_000,timeout=90):
    """Exact minimum within fixed pattern/domains/radius on a certified input.

    domains maps mutable original IDs to allowed *changed* palette values;
    unspecified IDs allow every value except their original value.
    FOUND is conditional until the full independent verifier checks the result.
    UNKNOWN never proves NO_REPAIR or a minimum. This slice caps radius at two.
    """
    S=tuple(tuple(s) for s in supports);I=tuple(indices);n=len(I)
    M=tuple(range(n)) if mutable is None else tuple(mutable)
    if (type(dim) is not int or not 4<=dim<=84 or not 1<=n<5265
            or len(S)!=n+1 or len(set(map(frozenset,S)))!=len(S)
            or any(type(i) is not int or not 0<=i<51 for i in I)
            or type(pattern) is not int or not 0<=pattern<51
            or len(set(M))!=len(M) or any(type(v) is not int or not 0<=v<n for v in M)
            or type(radius) is not int or not 0<=radius<=2
            or type(max_calls) is not int or not 0<=max_calls<=20000
            or type(max_sets) is not int or not 0<=max_sets<=20000
            or type(budget) is not int or not 0<=budget<2**64
            or type(timeout) is not int or timeout<=0):
        raise ValueError("valid bounded repair domain required")
    P=palette()
    for s in S: _vector(dim,s,P[0])
    raw={} if domains is None else dict(domains)
    if any(type(v) is not int or v not in M for v in raw):
        raise ValueError("domains only for mutable original IDs")
    V={}
    for v in M:
        a=tuple(raw.get(v,tuple(j for j in range(51) if j!=I[v])))
        if (len(set(a))!=len(a) or any(type(j) is not int or not 0<=j<51 or j==I[v] for j in a)):
            raise ValueError("domain contains invalid or unchanged palette value")
        V[v]=tuple(sorted(a))
    effective=tuple(sorted(v for v in M if V[v]))
    tr=transversals(program,dim,S,I,pattern,mutable=effective,radius=radius,
                    max_calls=max_calls,budget=budget,timeout=timeout)
    calls=tr["calls"];visited=0;ledger=[]
    def result(status,reason=None,A=None,D=None):
        return dict(status=status,reason=reason,indices=A,changed=D,
                    minimum_radius=len(D) if status=="CONDITIONAL_FOUND" else None,
                    pattern=pattern,mutable=tuple(sorted(M)),radius=radius,
                    domains=V,transversal=tr,calls=calls,sets_examined=visited,
                    reinsertion_ledger=tuple(ledger))
    if tr["status"]!="COMPLETE":
        return result("UNKNOWN","TRANSVERSAL_"+tr["reason"])
    if not tr["minimal_sets"]:
        return result("NO_REPAIR","NO_TRANSVERSAL_WITHIN_RADIUS")
    # Every feasible change set contains a minimal transversal, but a
    # minimal transversal may not admit reinsertion; enumerate supersets too.
    class Stop(Exception): pass
    def ask(ids,values,v,D):
        nonlocal calls
        if calls==max_calls:
            raise Stop("CALL_CAP")
        calls+=1
        row=dict(deleted=D,owner=v,inserted=ids,values=values)
        try:
            q=spectrum(program,dim,tuple(S[i] for i in ids)+(S[v],),values,
                       budget=budget,timeout=timeout)
        except subprocess.TimeoutExpired:
            row["status"]="TIMEOUT";ledger.append(row);raise Stop("TIMEOUT")
        row["status"]=q["status"]
        if q["status"]!="COMPLETE":
            ledger.append(row);raise Stop("ORACLE_BUDGET")
        allowed=tuple(j for j in V[v] if j in q["allowed"])
        row["allowed_changed"]=allowed;ledger.append(row)
        return allowed
    def insert(ids,values,left,D):
        if not left:
            A=[None]*(n+1)
            for i,j in zip(ids,values): A[i]=j
            if any(j is None for j in A):
                raise ArithmeticError("incomplete original-ID reconstruction")
            return tuple(A)
        v,*rest=left
        for j in ask(ids,values,v,D):
            A=insert(ids+(v,),values+(j,),tuple(rest),D)
            if A is not None:
                return A
        return None
    try:
        for D in supersets(tr["minimal_sets"],effective,radius):
            if visited==max_sets:
                raise Stop("SET_CAP")
            visited+=1
            R=tuple(i for i in range(n) if i not in D)
            # Supersets of a feasible deletion remain feasible by heredity.
            # Deterministic order (smallest domain first) loses no solution:
            # every subset of any valid final assignment is valid.
            left=tuple(sorted(D,key=lambda v:(len(V[v]),v)))
            A=insert(R+(n,),tuple(I[i] for i in R)+(pattern,),left,D)
            if A is not None:
                actual=tuple(i for i in range(n) if A[i]!=I[i])
                if actual!=D or A[n]!=pattern or any(A[v] not in V[v] for v in D):
                    raise ArithmeticError("repair domain or original-ID mismatch")
                return result("CONDITIONAL_FOUND",A=A,D=D)
    except Stop as e:
        return result("UNKNOWN",str(e))
    return result("NO_REPAIR","EXHAUSTED_CHANGE_SETS_AND_DOMAINS")


def qualified(program,oracle,geometry,indices,pattern,directory,**kw):
    lines=geometry.splitlines();n,d=map(int,lines[0].split())
    S=tuple(tuple(map(int,s.split())) for s in lines[1:]);I=tuple(indices)
    if len(S)!=n or len(I)+1!=n or n>1032:
        raise ValueError("bounded one-new-owner geometry required")
    oldgeo=f"{n-1} {d}\n"+"\n".join(lines[1:-1])+"\n"
    before=verify_assignment(oracle,oldgeo,I,directory)
    z=joint(program,d,S,I,pattern,**kw)
    if z["status"]=="CONDITIONAL_FOUND":
        A=z["indices"]
        change=tuple(i for i in range(n-1) if A[i]!=I[i])
        if (len(A)!=n or change!=z["changed"] or len(change)>z["radius"]
                or not set(change)<=set(z["mutable"]) or A[-1]!=pattern
                or any(A[v] not in z["domains"][v] for v in change)):
            raise ArithmeticError("invalid joint repair result")
        z["checked"]=verify_assignment(oracle,geometry,A,directory)
        z["status"]="VERIFIED_REPAIR"
    z["old_checked"]=before
    return z


# A minimal deletion {0} is not sufficient with the restricted domains.
# A second change of owner 3 breaks a new pair collision induced by owner 0.
NONMINIMAL=((0,1,6,7),(0,1,4,5),(2,3,6,7),(8,9,10,11),
            (0,1,8,9),(6,7,10,11),(2,3,4,5))
NONMINIMAL_OLD=(0,0,0,0,0,36)


def geo(S,d):
    return f"{len(S)} {d}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)


def demo(work):
    exe=compile_native(work);oracle=compile_full(work)
    a=qualified(exe,oracle,geo(DOUBLE_D6,20),(0,)*10,0,work,radius=2)
    b=qualified(exe,oracle,geo(NONMINIMAL,12),NONMINIMAL_OLD,0,work,
                mutable=(0,3),domains={0:(1,),3:(1,)},radius=2)
    if (a["status"]!="VERIFIED_REPAIR" or a["minimum_radius"]!=2
            or b["status"]!="VERIFIED_REPAIR" or b["minimum_radius"]!=2
            or b["transversal"]["minimal_sets"]!=((0,),) or b["changed"]!=(0,3)):
        raise ArithmeticError("joint repair controls failed")
    return dict(double_d6=a,nonminimal=b)


if __name__=="__main__":
    with TemporaryDirectory() as work:
        print(json.dumps(demo(work),sort_keys=True))
