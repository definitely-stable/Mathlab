"""Partitioned exact verifier adapter and independent GF5 signature census."""
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
import shutil
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector, assignment_text

HERE=Path(__file__).resolve().parent


def coefficient(c,j):
    """Fixed deterministic routing matrix, not a random equality test."""
    x=(c+1)^((0x9e3779b9*(j+1))&0xffffffff)
    x=((x^(x>>16))*0x7feb352d)&0xffffffff
    x=((x^(x>>15))*0x846ca68b)&0xffffffff
    return (x^(x>>16))%5


def signature(s,p,h):
    return sum((sum(coefficient(c,j)*v for c,v in zip(s,p))%5)*5**j for j in range(h))


def sig_add(a,b,h):
    z=0
    for j in range(h):
        z+=((a%5+b%5)%5)*5**j
        a//=5;b//=5
    return z


def signature_census(supports,indices,h,max_updates=2_000_000):
    """Independent streaming DP: add each owner to smaller subsets in reverse order."""
    S=tuple(tuple(s) for s in supports);I=tuple(indices)
    if (type(h) is not int or not 0<=h<=6 or len(S)!=len(I)
            or any(type(i) is not int or not 0<=i<51 for i in I)
            or type(max_updates) is not int or max_updates<0):
        raise ValueError("valid signature census input required")
    B=5**h
    rows=[Counter() for _ in range(3)]
    work=0
    for s,i in zip(S,I):
        x=signature(s,palette()[i],h)
        for k in (2,1):
            work+=len(rows[k-1])
            if work>max_updates:
                raise RuntimeError("signature census budget exhausted")
            for y,v in rows[k-1].items():
                rows[k][sig_add(x,y,h)]+=v
        rows[0][x]+=1
    return tuple(tuple(row[b] for row in rows) for b in range(B))


def summarize(rows):
    if not rows or any(len(row)!=3 or any(type(x) is not int or x<0 for x in row) for row in rows):
        raise ValueError("nonempty exact three-order bucket ledger required")
    return dict(totals=tuple(sum(row[k] for row in rows) for k in range(3)),
                maximum=tuple(max(row[k] for row in rows) for k in range(3)),
                nonempty=tuple(sum(row[k]>0 for row in rows) for k in range(3)),
                checksum=tuple(sum((i+1)*row[k] for i,row in enumerate(rows))%1000000007 for k in range(3)))


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:
        raise RuntimeError("g++ required; no skipped verification")
    out=Path(directory)/"partition_verify"
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/"frontier_c3_w38_verifier.cpp"),"-o",str(out)],
                   check=True,timeout=60,capture_output=True,text=True)
    return out


def native(program,geometry,indices,directory,h=3,bucket_cap=150_000,
           sum_cap=30_000_000,pair_cap=14_000_000,plan_cap=20_000_000,mode="verify",
           original_ids=None,timeout=180):
    """VERIFIED only on full coverage. PLAN_ONLY and UNKNOWN certify no uniqueness."""
    lines=geometry.splitlines()
    n,d=map(int,lines[0].split())
    S=tuple(tuple(map(int,s.split())) for s in lines[1:])
    I=tuple(indices)
    V=tuple(range(n)) if original_ids is None else tuple(original_ids)
    if (not 1<=n<=5265 or not 4<=d<=84 or len(S)!=n or len(I)!=n or len(V)!=n
            or len(set(V))!=n or any(type(i) is not int or i<0 for i in V)
            or len(set(map(frozenset,S)))!=n or any(type(i) is not int or not 0<=i<51 for i in I)
            or type(h) is not int or not 0<=h<=6 or mode not in ("plan","verify")
            or any(type(x) is not int or not 0<=x<2**64 for x in (bucket_cap,sum_cap,pair_cap,plan_cap))):
        raise ValueError("bounded full original assignment required")
    X=tuple(_vector(d,s,palette()[i]) for s,i in zip(S,I))
    g=Path(directory)/"partition_geometry.txt";a=Path(directory)/"partition_assignment.txt"
    g.write_text(geometry,encoding="ascii");a.write_text(assignment_text(I),encoding="ascii")
    z=subprocess.run([str(program),str(g),str(a),str(h),str(bucket_cap),str(sum_cap),str(pair_cap),
                      str(plan_cap),mode],check=True,timeout=timeout,capture_output=True,text=True)
    out=z.stdout.splitlines();B=5**h;rows=None
    if not out:
        raise ArithmeticError("empty verification result")
    if out[0].startswith("PLAN "):
        if out[0]!=f"PLAN {n} {d} {h} {B}" or len(out)<B+2:
            raise ArithmeticError("invalid bucket plan")
        tmp=[]
        for i,line in enumerate(out[1:B+1]):
            b,*row=map(int,line.split())
            if b!=i or len(row)!=3 or any(v<0 for v in row):
                raise ArithmeticError("invalid bucket row")
            tmp.append(tuple(row))
        rows=tuple(tmp);out=out[B+1:]
    status,*rest=out[0].split()
    if status!="STATUS" or len(rest)!=5:
        raise ArithmeticError("invalid status")
    state,reason,*checked=rest;checked=tuple(map(int,checked))
    total=tuple(comb(n,k) for k in (1,2,3))
    if any(not 0<=x<=y for x,y in zip(checked,total)):
        raise ArithmeticError("invalid coverage")
    summary=None if rows is None else summarize(rows)
    if summary is not None and summary["totals"]!=total:
        raise ArithmeticError("incomplete routing ledger")
    result=dict(status=state,reason=reason,checked=checked,rows=rows,summary=summary,
                pair_id_payload_bytes=4*total[1],key_payload_bytes=None if rows is None else 32*max(summary["maximum"]),
                witness=None)
    if state=="VERIFIED":
        if (mode!="verify" or reason!="NONE" or rows is None or checked!=total or len(out)!=1
                or max(summary["maximum"])>bucket_cap or sum(total)>sum_cap
                or total[1]>pair_cap or B*n>plan_cap):
            raise ArithmeticError("unearned verification")
    elif state=="PLAN_ONLY":
        if mode!="plan" or reason!="NONE" or rows is None or any(checked) or len(out)!=1:
            raise ArithmeticError("invalid plan-only result")
    elif state=="UNKNOWN":
        if any(checked) or len(out)!=1:
            raise ArithmeticError("invalid unstarted verification")
        gates={"PAIR_CAP":total[1]>pair_cap,"PLAN_CAP":B*n>plan_cap,
               "BUCKET_CAP":rows is not None and max(summary["maximum"])>bucket_cap,
               "SUM_CAP":sum(total)>sum_cap}
        if not gates.get(reason,False) or (rows is None)!=(reason in ("PAIR_CAP","PLAN_CAP")):
            raise ArithmeticError("invalid budget reason")
    elif state=="COLLISION":
        if mode!="verify" or rows is None or reason!="DUPLICATE" or len(out)!=2:
            raise ArithmeticError("invalid collision status")
        marker,k,b,*ids=out[1].split()
        k,b=int(k),int(b);ids=tuple(map(int,ids))
        if (marker!="WITNESS" or k not in (1,2,3) or not 0<=b<B or len(ids)!=2*k
                or any(not 0<=i<n for i in ids)):
            raise ArithmeticError("invalid collision IDs")
        l,r=ids[:k],ids[k:]
        if l!=tuple(sorted(set(l))) or r!=tuple(sorted(set(r))) or l==r:
            raise ArithmeticError("not distinct original subsets")
        def literal(T):
            return tuple(sum(X[i][c] for i in T)%5 for c in range(d))
        v=literal(l)
        if v!=literal(r) or signature(range(d),v,h)!=b:
            raise ArithmeticError("collision witness is not literal GF5 equality")
        result["witness"]=dict(order=k,bucket=b,left=tuple(V[i] for i in l),right=tuple(V[i] for i in r))
    else:
        raise ArithmeticError("unknown verifier status")
    return result
