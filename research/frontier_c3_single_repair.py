"""Exact radius-one coefficient repair on a separately certified old prefix.

All owner identities are original positions; temporary deletion/reordering is
only for the spectrum oracle. Never modifies a frozen checkpoint.
"""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import json

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector
from frontier_c3_forbidden_spectrum import spectrum, compile_native
from frontier_c3_w38_verifier import native as full, compile_native as compile_full
from frontier_c3_compressed_index import geometry_text
from math import comb
from hashlib import sha256
from frontier_c3_incremental import assignment_text


def repair(program, dim, supports, indices, patterns=None, mutable=None,
           max_calls=32, budget=1_000_000_000, timeout=180):
    """CONDITIONAL_FOUND or exhaustive NO_REPAIR only within the stated domain.

    Search distance <=1 on old owners, plus arbitrary allowed new pattern.
    The old assignment must be certified; caller must also certify any result.
    An UNKNOWN or timeout is not a negative decision. All oracle calls count,
    even failed ones. The per-call budget excludes index construction.
    """
    S=tuple(tuple(s) for s in supports); I=tuple(indices); n=len(I)
    P=palette()
    T=tuple(range(51)) if patterns is None else tuple(patterns)
    M=tuple(range(n)) if mutable is None else tuple(mutable)
    if (type(dim) is not int or not 4<=dim<=84 or not 1<=n<5265
            or len(S)!=n+1 or len(set(map(frozenset,S)))!=len(S)
            or any(type(i) is not int or not 0<=i<51 for i in I+T)
            or not T or len(set(T))!=len(T) or len(set(M))!=len(M)
            or any(type(i) is not int or not 0<=i<n for i in M)
            or type(max_calls) is not int or not 0<=max_calls<=10000
            or type(budget) is not int or not 0<=budget<2**64
            or type(timeout) is not int or timeout<=0):
        raise ValueError("valid bounded repair domain required")
    for s in S: _vector(dim,s,P[0])
    M=set(M); calls=0; ledger=[]; cache={}; plan=None; explored=0
    def answer(status, candidate=None, changed=None, reason=None):
        return dict(status=status,reason=reason,indices=candidate,changed=changed,
                    calls=calls,explored=explored,plan=plan,ledger=tuple(ledger),
                    target_patterns=T,mutable=tuple(sorted(M)))
    def ask(tag, ids, old, target):
        nonlocal calls
        if calls==max_calls:
            return None,"CALL_CAP"
        calls+=1
        try:
            z=spectrum(program,dim,tuple(S[i] for i in ids)+(S[target],),
                       old,budget=budget,timeout=timeout)
        except subprocess.TimeoutExpired:
            ledger.append(dict(stage=tag,owner=target,status="TIMEOUT"))
            return None,"TIMEOUT"
        ledger.append(dict(stage=tag,owner=target,status=z["status"],
                           forbidden=None if z["status"]!="COMPLETE" else len(z["forbidden"])))
        if z["status"]!="COMPLETE":
            return None,"ORACLE_BUDGET"
        return z,None
    z,stop=ask("initial",tuple(range(n)),I,n)
    if stop: return answer("UNKNOWN",reason=stop)
    for p in T:
        if p in z["allowed"]:
            return answer("CONDITIONAL_FOUND",I+(p,),())
    # For each chosen pattern, at least one old owner in any literal disjoint
    # trade must change. Only one witness is needed for complete pruning at
    # radius one; additional witnesses may reduce the domain further.
    tasks=[]
    for p in T:
        l,r=z["witnesses"][p]
        old_ids=(set(l)|set(r))-{n}
        for v in sorted(old_ids&M):
            tasks.append((p,v))
    plan=dict(initial_forbidden=len(z["forbidden"]),candidate_pairs=len(tasks),
              naive_pairs=len(T)*len(M),pruned_pairs=len(T)*len(M)-len(tasks))
    # Prefer low multiplicity values; still enumerate every feasible pair.
    tasks.sort(key=lambda t:(sum(z["counts"][t[0]]),t[0],t[1]))
    for p,v in tasks:
        R=tuple(i for i in range(n) if i!=v)
        J=tuple(I[i] for i in R)
        if v not in cache:
            q,stop=ask("delete_then_new",R,J,n)
            if stop: return answer("UNKNOWN",reason=stop)
            cache[v]=q["allowed"]
        if p not in cache[v]:
            explored+=1
            continue
        # The deleted prefix is certified by heredity; appending p is now
        # certified by the complete spectrum. Reinsertion is another exact
        # extension, with the original support of v and all 51 values.
        q,stop=ask("reinsert",R+(n,),J+(p,),v)
        if stop: return answer("UNKNOWN",reason=stop)
        explored+=1
        for c in q["allowed"]:
            if c==I[v]:
                # Initial p was forbidden; reinserting the same old value
                # would reproduce the original forbidden assignment.
                raise ArithmeticError("inconsistent spectra")
            A=list(I); A[v]=c; A.append(p)
            return answer("CONDITIONAL_FOUND",tuple(A),(v,))
    if explored!=len(tasks):
        raise ArithmeticError("incomplete repair ledger")
    return answer("NO_REPAIR",reason="EXHAUSTED_RADIUS_ONE")


def qualified(program, oracle, geometry, indices, directory,
              patterns=None, mutable=None, max_calls=32,
              budget=1_000_000_000, timeout=180):
    """Full exact verification of input and output; no output certificate on failure."""
    lines=geometry.splitlines(); n,d=map(int,lines[0].split())
    S=tuple(tuple(map(int,s.split())) for s in lines[1:])
    I=tuple(indices)
    if n!=len(S) or n!=len(I)+1:
        raise ValueError("one new original owner required")
    oldgeo=f"{n-1} {d}\n"+"\n".join(lines[1:-1])+"\n"
    def verify(g,A):
        k=len(A)
        z=full(oracle,g,A,directory,h=4,bucket_cap=500_000,
               sum_cap=200_000_000,pair_cap=comb(1025,2),plan_cap=625*1025,
               timeout=timeout)
        if z["status"]!="VERIFIED" or z["checked"]!=tuple(comb(k,j) for j in (1,2,3)):
            raise ArithmeticError("full independent certificate required: "+z["status"])
        return z["checked"]
    before=verify(oldgeo,I)
    z=repair(program,d,S,I,patterns,mutable,max_calls,budget,timeout)
    if z["status"]=="CONDITIONAL_FOUND":
        A=z["indices"]
        change=tuple(i for i in range(len(I)) if A[i]!=I[i])
        if (len(A)!=n or change!=z["changed"] or len(change)>1
                or not set(change)<=set(z["mutable"]) or A[-1] not in z["target_patterns"]):
            raise ArithmeticError("repair domain mismatch")
        z["checked"]=verify(geometry,A)
        z["status"]="VERIFIED_REPAIR"
    z["old_checked"]=before
    return z


def hosted1024():
    """Frozen #887 artifact receipt, reconstructed against original #882 geometry."""
    from frontier_c3_w38_progressive import frozen
    root=Path(__file__).resolve().parents[1]
    c=json.loads((root/"docs/research/catalog/frontier-2026-c3-w38-1024-receipt.json").read_text())
    g,A=frozen()
    I=A+tuple(c["suffix_palette_indices"])
    def digest(s): return sha256(s.encode("ascii")).hexdigest()
    if (c["scope"]!="FIRST_ORIGINAL_FLAGS_ONLY" or c["anchor_length"]!=768
            or c["prefix_length"]!=1024 or len(I)!=1024
            or any(type(i) is not int or not 0<=i<51 for i in I)
            or c["full_source_sha256"]!=digest(geometry_text(g))
            or c["sum_counts"]!=[comb(1024,k) for k in (1,2,3)]
            or [q["n"] for q in c["checkpoints"]]!=[832,896,960,1024]):
        raise ArithmeticError("invalid hosted receipt")
    for q in c["checkpoints"]:
        n=q["n"]
        if (digest(geometry_text(g,range(n)))!=q["source"]
                or digest(assignment_text(I[:n]))!=q["assignment"]):
            raise ArithmeticError("hosted checkpoint digest mismatch")
    return g,I


def demo(directory):
    """Genuine W32 forced-forbidden target; actual hosted W38-1024 diagnostic."""
    from gio_generalized_gq import model
    root=Path(__file__).resolve().parents[1]
    a=tuple(json.loads((root/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())["palette_indices"])
    exe=compile_native(directory); oracle=compile_full(directory)
    g=model("W32","correlated"); geo=geometry_text(g,range(45))
    S=tuple(tuple(map(int,s.split())) for s in geo.splitlines()[1:])
    dim=int(geo.splitlines()[0].split()[1])
    q=spectrum(exe,dim,S,a[:44])
    if q["status"]!="COMPLETE" or not q["forbidden"]:
        raise ArithmeticError("missing genuine forbidden control")
    # Try forced forbidden values, not the trivially available original value.
    p=min(q["forbidden"],key=lambda j:(sum(q["counts"][j]),j))
    z=qualified(exe,oracle,geo,a[:44],directory,patterns=(p,),max_calls=32)
    # Freshly qualify the actual 1024 receipt before any conditional query.
    h,I=hosted1024()
    base=full(oracle,geometry_text(h,range(1024)),I,directory,h=4,
              bucket_cap=500_000,sum_cap=200_000_000,pair_cap=comb(1025,2),
              plan_cap=625*1025,timeout=180)
    expected=tuple(comb(1024,k) for k in (1,2,3))
    if base["status"]!="VERIFIED" or base["checked"]!=expected:
        raise ArithmeticError("hosted 1024 full verification failed")
    geo38=geometry_text(h,range(1025))
    S38=tuple(tuple(map(int,s.split())) for s in geo38.splitlines()[1:])
    w38=dict(base_checked=base["checked"],initial_forbidden=None,
             eligible_forced_values=None,result=None,protected=960)
    try:
        q38=spectrum(exe,70,S38,I,budget=1_000_000_000,timeout=90)
    except subprocess.TimeoutExpired:
        w38["diagnostic_status"]="TIMEOUT"
        return dict(w32=z,w38=w38)
    w38["diagnostic_status"]=q38["status"]
    if q38["status"]!="COMPLETE":
        return dict(w32=z,w38=w38)
    bad=q38["forbidden"]
    eligible=[j for j in bad if any(960<=i<1024 for side in q38["witnesses"][j] for i in side)]
    w38.update(initial_forbidden=len(bad),eligible_forced_values=len(eligible))
    if eligible:
        p38=min(eligible,key=lambda j:(sum(q38["counts"][j]),j))
        w38["result"]=qualified(exe,oracle,geo38,I,directory,patterns=(p38,),
                               mutable=range(960,1024),max_calls=6,timeout=90)
    return dict(w32=z,w38=w38)


if __name__=="__main__":
    with TemporaryDirectory() as work:
        print(json.dumps(demo(work),sort_keys=True))
