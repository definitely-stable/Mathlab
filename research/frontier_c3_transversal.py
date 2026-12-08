"""Exact bounded transversal enumeration via lazy literal collision witnesses.

Conditional on a certified old prefix, fixed original supports and one new
palette value. A deletion certificate is NOT a coefficient-repair certificate.
"""
from pathlib import Path
from math import comb
from hashlib import sha256
from tempfile import TemporaryDirectory
import json
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector, assignment_text
from frontier_c3_forbidden_spectrum import spectrum, compile_native
from frontier_c3_w38_verifier import native as full, compile_native as compile_full
from frontier_c3_single_repair import hosted1024
from frontier_c3_compressed_index import geometry_text

MAX_W38 = 1032


def transversals(program, dim, supports, indices, pattern, mutable=None,
                 radius=2, max_calls=64, budget=1_000_000_000, timeout=90):
    """Enumerate all inclusion-minimal hitting sets of size <=radius.

    A complete spectrum on the surviving certified subset is a separation
    oracle. COMPLETE is exhaustive only in the specified deletion domain.
    UNKNOWN may return feasible deletions but never claims minimality.
    """
    S=tuple(tuple(s) for s in supports); I=tuple(indices); n=len(I)
    M=tuple(range(n)) if mutable is None else tuple(mutable)
    if (type(dim) is not int or not 4<=dim<=84 or not 1<=n<5265
            or len(S)!=n+1 or len(set(map(frozenset,S)))!=len(S)
            or any(type(i) is not int or not 0<=i<51 for i in I)
            or type(pattern) is not int or not 0<=pattern<51
            or len(set(M))!=len(M) or any(type(v) is not int or not 0<=v<n for v in M)
            or type(radius) is not int or not 0<=radius<=6
            or type(max_calls) is not int or not 0<=max_calls<=20000
            or type(budget) is not int or not 0<=budget<2**64
            or type(timeout) is not int or timeout<=0):
        raise ValueError("valid bounded fixed-pattern deletion domain required")
    P=palette()
    X=tuple(_vector(dim,s,P[j]) for s,j in zip(S,I+(pattern,)))
    M=frozenset(M)
    todo=[frozenset()]; seen=set(); feasible=set(); witnesses=set()
    calls=0; ledger=[]; reason=None
    def order(D): return (len(D),tuple(sorted(D)))
    def minimal(sets):
        out=[]
        for D in sorted(sets,key=order):
            if not any(F<=D for F in out):
                out.append(D)
        return out
    while todo:
        D=todo.pop()
        if D in seen or any(F<=D for F in feasible):
            continue
        if calls==max_calls:
            reason="CALL_CAP"; break
        seen.add(D)
        R=tuple(i for i in range(n) if i not in D)
        calls+=1
        row=dict(deleted=tuple(sorted(D)))
        try:
            q=spectrum(program,dim,tuple(S[i] for i in R)+(S[n],),
                       tuple(I[i] for i in R),budget=budget,timeout=timeout)
        except subprocess.TimeoutExpired:
            row["status"]="TIMEOUT";ledger.append(row);reason="TIMEOUT";break
        row["status"]=q["status"]
        if q["status"]!="COMPLETE":
            ledger.append(row);reason="ORACLE_BUDGET";break
        if pattern in q["allowed"]:
            feasible.add(D);row["status"]="ALLOWED";ledger.append(row);continue
        # Translate local surviving positions back to literal original IDs.
        l,r=q["witnesses"][pattern]
        mapping=R+(n,)
        L=tuple(sorted(mapping[i] for i in l)); Q=tuple(sorted(mapping[i] for i in r))
        W=frozenset(L+Q)-{n}
        if (len(L)!=len(Q) or len(L) not in (2,3) or len(set(L+Q))!=2*len(L)
                or n not in Q or n in L or W&D
                or any((sum(X[i][c] for i in L)-sum(X[i][c] for i in Q))%5
                       for c in range(dim))):
            raise ArithmeticError("invalid original-ID literal witness")
        edge=W&M
        witnesses.add((L,Q))
        row.update(status="FORBIDDEN",witness=(L,Q),branch=tuple(sorted(edge)))
        ledger.append(row)
        if not edge or len(D)==radius:
            continue
        # Every feasible superset of D must hit this particular surviving edge.
        for v in sorted(edge,reverse=True):
            todo.append(D|{v})
    complete=reason is None
    if complete and todo:
        raise ArithmeticError("unexplored deletion nodes")
    F=minimal(feasible)
    # Packing bound uses projected mutable edges. Empty edge rules out *all*
    # mutable-only repairs; nonempty pairwise disjoint edges give a lower bound.
    edges={frozenset(L+Q)&M for L,Q in witnesses}
    locked=frozenset() in edges
    packing=[]; used=set()
    for E in sorted((e for e in edges if e),key=order):
        if not E&used:
            packing.append(tuple(sorted(E)));used.update(E)
    if locked and F:
        raise ArithmeticError("locked witness contradicts feasible deletion")
    minimum=len(F[0]) if complete and F else None
    lb=minimum if minimum is not None else max(len(packing),radius+1 if complete else 0)
    if F and lb>len(F[0]):
        raise ArithmeticError("packing bound contradicts feasible deletion")
    return dict(status="COMPLETE" if complete else "UNKNOWN",reason=reason,
                pattern=pattern,mutable=tuple(sorted(M)),radius=radius,calls=calls,
                minimal_sets=tuple(tuple(sorted(D)) for D in F) if complete else None,
                feasible_deletions=tuple(tuple(sorted(D)) for D in F),
                minimum=minimum,lower_bound=lb,locked_witness=locked,
                packing=tuple(packing),witnesses=tuple(sorted(witnesses)),ledger=tuple(ledger))


def verify_assignment(oracle, geometry, indices, directory, timeout=180):
    n=len(indices)
    z=full(oracle,geometry,indices,directory,h=4,bucket_cap=500_000,
           sum_cap=200_000_000,pair_cap=comb(MAX_W38,2),
           plan_cap=625*MAX_W38,timeout=timeout)
    if z["status"]!="VERIFIED" or z["checked"]!=tuple(comb(n,k) for k in (1,2,3)):
        raise ArithmeticError("full independent certificate required: "+z["status"])
    return z["checked"]


def qualified(program, oracle, geometry, indices, pattern, directory, **kw):
    """Full input check and full check of each returned feasible deletion."""
    lines=geometry.splitlines(); n,d=map(int,lines[0].split())
    S=tuple(tuple(map(int,s.split())) for s in lines[1:])
    I=tuple(indices)
    if len(S)!=n or len(I)+1!=n or n>MAX_W38:
        raise ValueError("bounded one-new-owner geometry required")
    def geo(rows):
        return f"{len(rows)} {d}\n"+"".join(" ".join(map(str,s))+"\n" for s in rows)
    before=verify_assignment(oracle,geo(S[:-1]),I,directory)
    z=transversals(program,d,S,I,pattern,**kw)
    checked=[]
    for D in z["feasible_deletions"]:
        R=tuple(i for i in range(n-1) if i not in D)
        A=tuple(I[i] for i in R)+(pattern,)
        Q=tuple(S[i] for i in R)+(S[-1],)
        checked.append(dict(deleted=D,checked=verify_assignment(oracle,geo(Q),A,directory)))
    z.update(old_checked=before,deletion_checks=tuple(checked))
    return z


# Two disjoint genuine weight-four signed six-owner trades sharing only
# the new column. Synthetic, not a GQ instance. The old ten columns are
# certified by the dense test and independent full oracle.
DOUBLE_D6=((4,5,6,7),(8,9,10,11),(0,1,4,8),(2,5,6,9),(3,7,10,11),
           (12,13,14,15),(16,17,18,19),(0,1,12,16),(2,13,14,17),
           (3,15,18,19),(0,1,2,3))


def demo(directory):
    exe=compile_native(directory); oracle=compile_full(directory)
    geo="11 20\n"+"".join(" ".join(map(str,s))+"\n" for s in DOUBLE_D6)
    one=qualified(exe,oracle,geo,(0,)*10,0,directory,radius=1)
    two=qualified(exe,oracle,geo,(0,)*10,0,directory,radius=2)
    if (one["status"]!="COMPLETE" or one["minimal_sets"] or one["lower_bound"]!=2
            or two["status"]!="COMPLETE" or two["minimum"]!=2 or len(two["minimal_sets"])!=25):
        raise ArithmeticError("double D6 transversal control failed")
    return dict(radius_one=one,radius_two=two)


def advance(directory):
    """Bounded monotone W38 spectrum diagnostic; full verification before output."""
    exe=compile_native(directory); oracle=compile_full(directory)
    g,A=hosted1024()
    before=verify_assignment(oracle,geometry_text(g,range(len(A))),A,directory)
    I=A; ledger=[]; status="COMPLETE"
    for n in range(len(A),MAX_W38):
        geo=geometry_text(g,range(n+1))
        S=tuple(tuple(map(int,s.split())) for s in geo.splitlines()[1:])
        try:
            q=spectrum(exe,70,S,I,budget=1_000_000_000,timeout=90)
        except subprocess.TimeoutExpired:
            status="TIMEOUT";break
        if q["status"]!="COMPLETE":
            status="UNKNOWN";break
        row=dict(owner=n,forbidden=q["forbidden"],allowed=q["allowed"],
                 counts=q["counts"],chosen=None)
        if not q["allowed"]:
            ledger.append(row);status="BLOCKED";break
        p=min(q["allowed"])
        row["chosen"]=p;ledger.append(row);I=I+(p,)
    geo=geometry_text(g,range(len(I)))
    after=verify_assignment(oracle,geo,I,directory)
    if I[:len(A)]!=A:
        raise ArithmeticError("frozen prefix changed")
    def digest(s): return sha256(s.encode("ascii")).hexdigest()
    return dict(status=status,old_checked=before,checked=after,indices=I,
                prefix_length=len(I),source_sha256=digest(geo),
                assignment_sha256=digest(assignment_text(I)),
                anchor_assignment_sha256=digest(assignment_text(A)),
                ledger=ledger)


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("repair","advance"))
    args=p.parse_args()
    with TemporaryDirectory() as work:
        print(json.dumps(demo(work) if args.mode=="repair" else advance(work),sort_keys=True))
