"""Conditional exact delta range qualification; anchor must be fully certified.

Work counts are fresh keys sorted plus old keys scanned in active buckets.
A scan cap is not a bound on comparisons, time, or diagnostic witness replays.
"""
from pathlib import Path
from hashlib import sha256
from math import comb
import shutil
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector, assignment_text
from frontier_c3_w38_verifier import signature, signature_census
from frontier_c3_w38_shard import digest, counts, partition
from frontier_c3_weighted_shards import minimax

MAX_N=1344
H=5
WORKERS=3
PAIR_CAP=comb(MAX_N,2)
PLAN_CAP=5**H*MAX_N
CENSUS_CAP=2*PLAN_CAP
BUCKET_CAP=500_000
SCAN_CAP=200_000_000
HERE=Path(__file__).resolve().parent


def inputs(geometry,indices,m,h):
    n,d=map(int,geometry.splitlines()[0].split())
    S=tuple(tuple(map(int,row.split())) for row in geometry.splitlines()[1:])
    I=tuple(indices)
    if (type(m) is not int or not 1<=m<=n<=MAX_N or not 4<=d<=84
            or type(h) is not int or not 0<=h<=H or len(I)!=n or len(S)!=n
            or len(set(map(frozenset,S)))!=n or any(type(j) is not int or not 0<=j<51 for j in I)
            or geometry!=geo(S,d)):
        raise ValueError("invalid bounded canonical delta input")
    X=tuple(_vector(d,s,palette()[j]) for s,j in zip(S,I))
    return n,d,S,I,X


def geo(S,d):
    return f"{len(S)} {d}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)


def identity(geometry,I,m,h):
    n,d,S,I,_=inputs(geometry,I,m,h)
    return dict(schema="frontier-c3-delta-range-v1",n=n,old=m,dim=d,h=h,buckets=5**h,
                source_sha256=digest(geometry),assignment_sha256=digest(assignment_text(I)),
                anchor_source_sha256=digest(geo(S[:m],d)),
                anchor_assignment_sha256=digest(assignment_text(I[:m])),
                native_source_sha256=sha256((HERE/"frontier_c3_sharded_delta.cpp").read_bytes()).hexdigest())


def limits(bucket_cap=BUCKET_CAP,scan_cap=SCAN_CAP,pair_cap=PAIR_CAP,plan_cap=PLAN_CAP):
    values=(bucket_cap,scan_cap,pair_cap,plan_cap)
    if any(type(x) is not int or not 0<=x<=cap
           for x,cap in zip(values,(BUCKET_CAP,SCAN_CAP,PAIR_CAP,PLAN_CAP))):
        raise ValueError("invalid bounded delta resource caps")
    return dict(bucket=bucket_cap,scan=scan_cap,pairs=pair_cap,plan=plan_cap)


def ledger(rows):
    # Each row holds old count then new count for orders 1,2,3.
    fresh=tuple(sum(row[3+j] for row in rows) for j in range(3))
    scanned=tuple(sum(row[j] for row in rows if row[3+j]) for j in range(3))
    skipped=tuple(sum(row[j] for row in rows if not row[3+j]) for j in range(3))
    return dict(fresh=fresh,scanned=scanned,skipped=skipped,work=sum(fresh)+sum(scanned))


def schedule(geometry,I,m,h=H,k=WORKERS,**kw):
    n,d,S,I,_=inputs(geometry,I,m,h)
    caps=limits(**kw);B=5**h
    old=signature_census(S[:m],I[:m],h,max_updates=2*B*m)
    full=signature_census(S,I,h,max_updates=2*B*n)
    rows=tuple(a+tuple(y-x for x,y in zip(a,b)) for a,b in zip(old,full))
    if (len(rows)!=B or any(x<0 for row in rows for x in row)
            or tuple(sum(row[j] for row in old) for j in range(3))!=counts(m)
            or tuple(sum(row[j] for row in full) for j in range(3))!=counts(n)):
        raise ArithmeticError("independent delta census mismatch")
    w=tuple(sum(row[j]+row[j+3] for j in range(3) if row[j+3]) for row in rows)
    R,opt=minimax(w,k)
    peak=max(max(row[3:]) for row in rows)
    total=ledger(rows)
    blockers=[]
    if peak>caps["bucket"]: blockers.append("BUCKET_CAP")
    if opt>caps["scan"]: blockers.append("SUM_CAP")
    if comb(n,2)>caps["pairs"]: blockers.append("PAIR_CAP")
    if B*n>caps["plan"]: blockers.append("PLAN_CAP")
    return dict(identity=identity(geometry,I,m,h),caps=caps,rows=rows,ranges=R,workers=k,
                status="PLAN_FEASIBLE" if not blockers else "PLAN_INFEASIBLE",
                blockers=tuple(blockers),max_delta_bucket=peak,optimal_max_work=opt,
                census_update_bound=2*B*(m+n),full_counts=counts(n),
                total=total,shards=tuple(dict(interval=(a,b),**ledger(rows[a:b])) for a,b in R))


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None: raise RuntimeError("g++ required")
    out=Path(directory)/"delta_range_verify"
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/"frontier_c3_sharded_delta.cpp"),
                    "-o",str(out)],check=True,timeout=60,capture_output=True,text=True)
    return out


def native(program,geometry,I,m,directory,lo,hi,h=H,timeout=180,**kw):
    n,d,S,I,X=inputs(geometry,I,m,h)
    caps=limits(**kw);B=5**h
    if type(lo) is not int or type(hi) is not int or not 0<=lo<hi<=B:
        raise ValueError("invalid half-open interval")
    g=Path(directory)/"delta_range_geometry.txt";a=Path(directory)/"delta_range_assignment.txt"
    g.write_text(geometry,encoding="ascii");a.write_text(assignment_text(I),encoding="ascii")
    p=subprocess.run([str(program),str(g),str(a),str(h),str(caps["bucket"]),str(caps["scan"]),
                      str(caps["pairs"]),str(caps["plan"]),str(m),str(lo),str(hi)],
                     check=True,timeout=timeout,capture_output=True,text=True)
    out=p.stdout.splitlines();rows=None
    if not out: raise ArithmeticError("empty delta result")
    if out[0].startswith("DELTA_RANGE_PLAN "):
        if out[0]!=f"DELTA_RANGE_PLAN {n} {m} {d} {h} {B} {lo} {hi}" or len(out)<hi-lo+2:
            raise ArithmeticError("invalid delta range plan")
        tmp=[]
        for i,line in enumerate(out[1:hi-lo+1],lo):
            b,*row=map(int,line.split())
            if b!=i or len(row)!=6 or any(x<0 for x in row):
                raise ArithmeticError("invalid bucket row")
            tmp.append(tuple(row))
        rows=tuple(tmp);out=out[hi-lo+1:]
    mark,state,reason,*values=out[0].split()
    if mark!="STATUS" or len(values)!=9: raise ArithmeticError("invalid delta status")
    values=tuple(map(int,values))
    actual=dict(fresh=values[:3],scanned=values[3:6],skipped=values[6:])
    actual["work"]=sum(values[:6])
    want=ledger(rows) if rows is not None else None
    if any(x<0 for x in values) or (want is not None and any(
            x>y for key in ("fresh","scanned","skipped") for x,y in zip(actual[key],want[key]))):
        raise ArithmeticError("invalid delta coverage")
    gates={"PAIR_CAP":comb(n,2)>caps["pairs"],"PLAN_CAP":B*n>caps["plan"],
           "BUCKET_CAP":rows is not None and max(max(row[3:]) for row in rows)>caps["bucket"],
           "SUM_CAP":want is not None and want["work"]>caps["scan"]}
    z=dict(identity=identity(geometry,I,m,h),interval=(lo,hi),caps=caps,rows=rows,
           status=state,reason=reason,coverage=actual,witness=None)
    if state=="DELTA_SHARD_VERIFIED":
        if reason!="NONE" or rows is None or actual!=want or any(gates.values()) or len(out)!=1:
            raise ArithmeticError("unearned delta shard certificate")
    elif state=="UNKNOWN":
        if any(values) or len(out)!=1 or not gates.get(reason,False) or (
                (rows is None)!=(reason in ("PAIR_CAP","PLAN_CAP"))):
            raise ArithmeticError("invalid resource refusal")
    elif state=="COLLISION":
        if rows is None or any(gates.values()) or reason!="DUPLICATE" or len(out)!=2:
            raise ArithmeticError("invalid collision state")
        tag,k,b,*ids=out[1].split()
        k,b=int(k),int(b);ids=tuple(map(int,ids))
        if (tag!="WITNESS" or k not in (1,2,3) or not lo<=b<hi or len(ids)!=2*k
                or any(not 0<=i<n for i in ids) or max(ids)<m):
            raise ArithmeticError("invalid delta witness")
        l,r=ids[:k],ids[k:]
        if l!=tuple(sorted(set(l))) or r!=tuple(sorted(set(r))) or l==r:
            raise ArithmeticError("invalid distinct subsets")
        def literal(T): return tuple(sum(X[i][c] for i in T)%5 for c in range(d))
        v=literal(l)
        if v!=literal(r) or signature(range(d),v,h)!=b:
            raise ArithmeticError("invalid literal GF5 equality")
        z["witness"]=dict(order=k,bucket=b,left=l,right=r)
    else:
        raise ArithmeticError("invalid state")
    return z


def aggregate(geometry,I,m,receipts,*,anchor,h=H,k=WORKERS,**kw):
    """Conditional on a trusted independently VERIFIED anchor, not arbitrary JSON."""
    n,d,S,I,_=inputs(geometry,I,m,h)
    p=schedule(geometry,I,m,h,k,**kw)
    ident=p["identity"]
    # Bind the actual verified old geometry and coefficients, regardless of its h.
    aid=anchor["identity"]
    if (anchor["status"]!="VERIFIED" or tuple(anchor["checked"])!=counts(m)
            or aid["n"]!=m or aid["dim"]!=d
            or aid["source_sha256"]!=ident["anchor_source_sha256"]
            or aid["assignment_sha256"]!=ident["anchor_assignment_sha256"]):
        raise ArithmeticError("missing or foreign verified anchor")
    if p["status"]!="PLAN_FEASIBLE": raise ArithmeticError("infeasible delta plan")
    R=partition(p["ranges"],5**h)
    found={}
    for z in receipts:
        if set(z)!={"identity","interval","caps","rows","status","reason","coverage","witness"}:
            raise ArithmeticError("invalid receipt schema")
        span=tuple(z["interval"])
        if span not in R or span in found or z["identity"]!=ident or z["caps"]!=p["caps"]:
            raise ArithmeticError("duplicate or foreign delta shard")
        if z["status"]!="DELTA_SHARD_VERIFIED" or z["reason"]!="NONE" or z["witness"] is not None:
            raise ArithmeticError("unverified delta shard")
        a,b=span;rows=tuple(tuple(row) for row in z["rows"])
        if any(type(x) is not int for row in rows for x in row) or rows!=p["rows"][a:b]:
            raise ArithmeticError("independent delta bucket mismatch")
        q=z["coverage"];want=ledger(rows)
        if (set(q)!=set(want) or type(q["work"]) is not int or q["work"]!=want["work"]
                or any(any(type(x) is not int for x in q[key]) or tuple(q[key])!=want[key]
                       for key in ("fresh","scanned","skipped"))):
            raise ArithmeticError("invalid delta coverage")
        found[span]=want
    if set(found)!=set(R): raise ArithmeticError("incomplete range partition")
    total=p["total"]
    if (total["fresh"]!=tuple(x-y for x,y in zip(counts(n),counts(m)))
            or tuple(x+y for x,y in zip(total["scanned"],total["skipped"]))!=counts(m)
            or max(v["work"] for v in found.values())!=p["optimal_max_work"]):
        raise ArithmeticError("delta aggregate invariant")
    return dict(status="DELTA_VERIFIED",identity=ident,anchor_identity=aid,
                conditional_on="TRUSTED_FULL_VERIFIED_ANCHOR",checked=counts(n),
                coverage=total,plan=p)
