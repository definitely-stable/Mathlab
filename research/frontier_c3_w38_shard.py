"""Exact bounded range-sharded verification.

Shard success is never a full certificate. Aggregate checks literal common
input identity, disjoint complete ranges, and independent signature census.
Workers are trusted executions of pinned source, not Byzantine proofs.
"""
from hashlib import sha256
from pathlib import Path
from math import comb
import json
import shutil
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector, assignment_text
from frontier_c3_w38_verifier import signature, signature_census

HERE=Path(__file__).resolve().parent
SCHEMA="frontier-c3-signature-range-v1"
MAX_N=1088
H=4
RANGES=((0,312),(312,625))
BUCKET_CAP=500_000
SHARD_SUM_CAP=200_000_000
PAIR_CAP=comb(MAX_N,2)
PLAN_CAP=625*MAX_N


def digest(s):
    return sha256(s.encode("ascii")).hexdigest()


def counts(n):
    return tuple(comb(n,k) for k in (1,2,3))


def inputs(geometry,indices,h,*,max_n=MAX_N,max_h=4):
    lines=geometry.splitlines()
    n,d=map(int,lines[0].split())
    S=tuple(tuple(map(int,s.split())) for s in lines[1:])
    I=tuple(indices)
    if (type(max_n) is not int or not (MAX_N<=max_n<=1152 or max_n==1280)
            or not 1<=n<=max_n or not 4<=d<=84 or len(S)!=n or len(I)!=n
            or len(set(map(frozenset,S)))!=n or any(type(i) is not int or not 0<=i<51 for i in I)
            or type(max_h) is not int or not 4<=max_h<=5
            or type(h) is not int or not 0<=h<=max_h):
        raise ValueError("invalid bounded original assignment")
    X=tuple(_vector(d,s,palette()[i]) for s,i in zip(S,I))
    # Canonical text prevents ambiguous transport receipts.
    if geometry!=f"{n} {d}\n"+"".join(" ".join(map(str,s))+"\n" for s in S):
        raise ValueError("noncanonical geometry")
    return n,d,S,I,X


def identity(geometry,I,h,*,max_n=MAX_N,max_h=4):
    n,d,_,I,_=inputs(geometry,I,h,max_n=max_n,max_h=max_h)
    return dict(schema=SCHEMA,n=n,dim=d,h=h,buckets=5**h,
                source_sha256=digest(geometry),assignment_sha256=digest(assignment_text(I)),
                native_source_sha256=sha256((HERE/"frontier_c3_w38_shard.cpp").read_bytes()).hexdigest())


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None: raise RuntimeError("g++ required")
    out=Path(directory)/"range_verify"
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/"frontier_c3_w38_shard.cpp"),
                    "-o",str(out)],check=True,timeout=60,capture_output=True,text=True)
    return out


def caps(bucket_cap,sum_cap,pair_cap,plan_cap):
    limits=(bucket_cap,sum_cap,pair_cap,plan_cap)
    if any(type(x) is not int or not 0<=x<2**64 for x in limits):
        raise ValueError("invalid resource cap")
    return dict(bucket=bucket_cap,sums=sum_cap,pairs=pair_cap,plan=plan_cap)


def native(program,geometry,indices,directory,lo,hi,h=H,bucket_cap=BUCKET_CAP,
           sum_cap=SHARD_SUM_CAP,pair_cap=PAIR_CAP,plan_cap=PLAN_CAP,timeout=180,*,max_n=MAX_N,max_h=4):
    n,d,S,I,X=inputs(geometry,indices,h,max_n=max_n,max_h=max_h)
    B=5**h
    limits=caps(bucket_cap,sum_cap,pair_cap,plan_cap)
    if type(lo) is not int or type(hi) is not int or not 0<=lo<hi<=B:
        raise ValueError("invalid half-open interval")
    g=Path(directory)/"range_geometry.txt"; a=Path(directory)/"range_assignment.txt"
    g.write_text(geometry,encoding="ascii"); a.write_text(assignment_text(I),encoding="ascii")
    z=subprocess.run([str(program),str(g),str(a),str(h),str(bucket_cap),str(sum_cap),
                      str(pair_cap),str(plan_cap),"verify",str(lo),str(hi)],
                     check=True,timeout=timeout,capture_output=True,text=True)
    out=z.stdout.splitlines(); rows=None
    if not out: raise ArithmeticError("empty shard result")
    if out[0].startswith("SHARD_PLAN "):
        if out[0]!=f"SHARD_PLAN {n} {d} {h} {B} {lo} {hi}" or len(out)<hi-lo+2:
            raise ArithmeticError("invalid shard plan")
        tmp=[]
        for b,line in enumerate(out[1:hi-lo+1],lo):
            j,*row=map(int,line.split())
            if j!=b or len(row)!=3 or any(v<0 for v in row):
                raise ArithmeticError("invalid bucket row")
            tmp.append(tuple(row))
        rows=tuple(tmp);out=out[hi-lo+1:]
    marker,state,reason,*checked=out[0].split()
    if marker!="STATUS" or len(checked)!=3:
        raise ArithmeticError("invalid status")
    checked=tuple(map(int,checked))
    total=counts(n)
    selected=None if rows is None else tuple(sum(row[k] for row in rows) for k in range(3))
    if (any(not 0<=x<=y for x,y in zip(checked,total))
            or (selected is not None and any(not 0<=x<=y for x,y in zip(selected,total)))
            or (selected is not None and any(x>y for x,y in zip(checked,selected)))):
        raise ArithmeticError("invalid shard coverage")
    maximum=None if rows is None else max(max(row) for row in rows)
    receipt=dict(identity=identity(geometry,I,h,max_n=max_n,max_h=max_h),interval=(lo,hi),caps=limits,
                 status=state,reason=reason,checked=checked,rows=rows,witness=None)
    gates={"PAIR_CAP":total[1]>pair_cap,"PLAN_CAP":B*n>plan_cap,
           "BUCKET_CAP":rows is not None and maximum>bucket_cap,
           "SUM_CAP":rows is not None and sum(selected)>sum_cap}
    if state=="SHARD_VERIFIED":
        if (reason!="NONE" or rows is None or checked!=selected or len(out)!=1 or any(gates.values())):
            raise ArithmeticError("unearned shard verification")
    elif state=="UNKNOWN":
        if any(checked) or len(out)!=1 or not gates.get(reason,False) or (
                (rows is None)!=(reason in ("PAIR_CAP","PLAN_CAP"))):
            raise ArithmeticError("invalid resource refusal")
    elif state=="COLLISION":
        if rows is None or reason!="DUPLICATE" or len(out)!=2 or any(gates.values()):
            raise ArithmeticError("invalid collision state")
        mark,k,b,*ids=out[1].split()
        k,b=int(k),int(b);ids=tuple(map(int,ids))
        if (mark!="WITNESS" or k not in (1,2,3) or not lo<=b<hi or len(ids)!=2*k
                or any(not 0<=i<n for i in ids)):
            raise ArithmeticError("invalid witness IDs")
        l,r=ids[:k],ids[k:]
        if l!=tuple(sorted(set(l))) or r!=tuple(sorted(set(r))) or l==r:
            raise ArithmeticError("invalid distinct subsets")
        def literal(T): return tuple(sum(X[i][c] for i in T)%5 for c in range(d))
        v=literal(l)
        if v!=literal(r) or signature(range(d),v,h)!=b:
            raise ArithmeticError("invalid literal GF5 equality")
        receipt["witness"]=dict(order=k,bucket=b,left=l,right=r)
    else:
        raise ArithmeticError("invalid shard state")
    return receipt


def partition(ranges,B):
    R=tuple(tuple(r) for r in ranges)
    if (not R or any(len(r)!=2 or any(type(x) is not int for x in r)
                     or not 0<=r[0]<r[1]<=B for r in R)):
        raise ValueError("invalid range partition")
    R=tuple(sorted(R))
    if R[0][0]!=0 or R[-1][1]!=B or any(a[1]!=b[0] for a,b in zip(R,R[1:])):
        raise ValueError("gap or overlap in range partition")
    return R


def aggregate(geometry,indices,receipts,ranges=RANGES,h=H,bucket_cap=BUCKET_CAP,
              sum_cap=SHARD_SUM_CAP,pair_cap=PAIR_CAP,plan_cap=PLAN_CAP,*,max_n=MAX_N,max_h=4,census_cap=2_000_000):
    """Fail closed on missing/duplicate/foreign/partial receipts.

    Independent DP enumerates *counts*, not exact key equality; the latter
    is certified by successful trusted native workers for each whole bucket.
    """
    n,d,S,I,_=inputs(geometry,indices,h,max_n=max_n,max_h=max_h)
    B=5**h; R=partition(ranges,B)
    ident=identity(geometry,I,h,max_n=max_n,max_h=max_h); limits=caps(bucket_cap,sum_cap,pair_cap,plan_cap)
    if type(census_cap) is not int or not 0<=census_cap<=8_000_000:
        raise ValueError("bounded independent census cap required")
    expected=signature_census(S,I,h,max_updates=census_cap)
    if tuple(sum(row[k] for row in expected) for k in range(3))!=counts(n):
        raise ArithmeticError("independent census failed")
    if comb(n,2)>pair_cap or B*n>plan_cap:
        raise ArithmeticError("global routing cap")
    found={}
    for receipt in receipts:
        if set(receipt)!={"identity","interval","caps","status","reason","checked","rows","witness"}:
            raise ArithmeticError("invalid receipt schema")
        span=tuple(receipt["interval"])
        if span not in R or span in found or receipt["identity"]!=ident or receipt["caps"]!=limits:
            raise ArithmeticError("duplicate or foreign shard receipt")
        if receipt["status"]!="SHARD_VERIFIED" or receipt["reason"]!="NONE" or receipt["witness"] is not None:
            raise ArithmeticError("unverified shard")
        lo,hi=span; rows=tuple(tuple(row) for row in receipt["rows"])
        if (any(type(x) is not int for row in rows for x in row) or rows!=expected[lo:hi]):
            raise ArithmeticError("independent bucket census mismatch")
        chk=tuple(receipt["checked"])
        want=tuple(sum(row[k] for row in rows) for k in range(3))
        if (any(type(x) is not int for x in chk) or chk!=want
                or max(max(row) for row in rows)>bucket_cap or sum(chk)>sum_cap):
            raise ArithmeticError("invalid per-shard coverage or cap")
        found[span]=chk
    if set(found)!=set(R):
        raise ArithmeticError("incomplete shard partition")
    total=tuple(sum(found[r][k] for r in R) for k in range(3))
    if total!=counts(n):
        raise ArithmeticError("aggregate coverage mismatch")
    return dict(status="VERIFIED",identity=ident,checked=total,
                shards=tuple(dict(interval=r,checked=found[r]) for r in R),
                total_sums=sum(total),max_shard_sums=max(sum(x) for x in found.values()),
                max_bucket_keys=max(max(row) for row in expected),
                caps=limits)
