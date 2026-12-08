"""Conditional delta verification; separate full-prefix trust gate and frozen hosted W38-832."""
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import shutil
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector, assignment_text
from frontier_c3_compressed_index import geometry_text
from frontier_c3_w38_verifier import signature, compile_native as compile_full
from frontier_c3_w38_durable import (frozen, digest, record, encode, atomic_write,
                                     writer_lock, verify_prefix, load)

HERE = Path(__file__).resolve().parent
CERT = HERE.parent/"docs/research/catalog/frontier-2026-c3-w38-832.json"


def counts(n):
    return tuple(comb(n,k) for k in (1,2,3))


def compile_delta(directory):
    cc = shutil.which("g++")
    if cc is None:
        raise RuntimeError("g++ required")
    out = Path(directory)/"delta_verify"
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",
                    str(HERE/"frontier_c3_w38_delta.cpp"),"-o",str(out)],
                   check=True,timeout=60,capture_output=True,text=True)
    return out


def delta(program, geometry, old_indices, indices, directory, h=4,
          bucket_cap=500_000, sum_cap=200_000_000, pair_cap=523_776,
          plan_cap=640_000, timeout=180):
    """DELTA_VERIFIED is conditional on independently certified old_indices.

    A digest or the returned status alone cannot certify the old prefix.
    No publication path calls this in lieu of #885's full verifier.
    """
    lines=geometry.splitlines()
    n,d=map(int,lines[0].split())
    S=tuple(tuple(map(int,s.split())) for s in lines[1:])
    I=tuple(indices); A=tuple(old_indices); m=len(A)
    if (not 1<=m<=n<=5265 or not 4<=d<=84 or len(S)!=n or len(I)!=n
            or I[:m]!=A or len(set(map(frozenset,S)))!=n
            or any(type(i) is not int or not 0<=i<51 for i in I+A)
            or type(h) is not int or not 0<=h<=6
            or any(type(v) is not int or not 0<=v<2**64
                   for v in (bucket_cap,sum_cap,pair_cap,plan_cap))):
        raise ValueError("valid unchanged certified prefix and bounded geometry required")
    X=tuple(_vector(d,s,palette()[i]) for s,i in zip(S,I))
    # Separate temporary paths even when several independent verifiers share a work dir.
    with TemporaryDirectory(dir=directory) as work:
        g=Path(work)/"geometry.txt"; a=Path(work)/"assignment.txt"
        g.write_text(geometry,encoding="ascii")
        a.write_text(assignment_text(I),encoding="ascii")
        z=subprocess.run([str(program),str(g),str(a),str(h),str(bucket_cap),
                          str(sum_cap),str(pair_cap),str(plan_cap),str(m)],
                         check=True,timeout=timeout,capture_output=True,text=True)
    out=z.stdout.splitlines(); B=5**h; rows=None
    if not out:
        raise ArithmeticError("empty delta output")
    if out[0].startswith("DELTA_PLAN "):
        if out[0]!=f"DELTA_PLAN {n} {m} {d} {h} {B}" or len(out)<B+2:
            raise ArithmeticError("invalid delta plan")
        tmp=[]
        for i,line in enumerate(out[1:B+1]):
            b,*row=map(int,line.split())
            if b!=i or len(row)!=6 or any(v<0 for v in row):
                raise ArithmeticError("invalid delta bucket")
            tmp.append(tuple(row))
        rows=tuple(tmp);out=out[B+1:]
    head=out[0].split()
    if len(head)!=12 or head[0]!="STATUS":
        raise ArithmeticError("invalid delta status")
    state,reason=head[1:3]
    nums=tuple(map(int,head[3:]));new,scanned,skipped=nums[:3],nums[3:6],nums[6:]
    old=counts(m);total=counts(n);diff=tuple(y-x for x,y in zip(old,total))
    if any(v<0 for v in nums) or any(x>y for x,y in zip(new,diff)) or any(
            x+y>z for x,y,z in zip(scanned,skipped,old)):
        raise ArithmeticError("invalid partial delta coverage")
    maximum=work=None;scan_plan=skip_plan=None
    if rows is not None:
        if tuple(sum(row[k] for row in rows) for k in range(6))!=old+diff:
            raise ArithmeticError("delta bucket census mismatch")
        maximum=max(max(row[3:]) for row in rows)
        scan_plan=tuple(sum(row[k] for row in rows if row[k+3]) for k in range(3))
        skip_plan=tuple(x-y for x,y in zip(old,scan_plan))
        work=sum(diff)+sum(scan_plan)
    witness=None
    if state=="DELTA_VERIFIED":
        if (reason!="NONE" or rows is None or len(out)!=1 or new!=diff
                or scanned!=scan_plan or skipped!=skip_plan
                or maximum>bucket_cap or work>sum_cap or total[1]>pair_cap or B*n>plan_cap):
            raise ArithmeticError("unearned conditional delta verification")
    elif state=="UNKNOWN":
        gates={"PAIR_CAP":total[1]>pair_cap,"PLAN_CAP":B*n>plan_cap,
               "BUCKET_CAP":rows is not None and maximum>bucket_cap,
               "SUM_CAP":rows is not None and work>sum_cap}
        if (len(out)!=1 or any(nums) or not gates.get(reason,False)
                or (rows is None)!=(reason in ("PAIR_CAP","PLAN_CAP"))):
            raise ArithmeticError("invalid delta budget status")
    elif state=="COLLISION":
        if reason!="DUPLICATE" or rows is None or len(out)!=2:
            raise ArithmeticError("invalid delta collision")
        marker,k,b,*ids=out[1].split()
        k,b=int(k),int(b);ids=tuple(map(int,ids))
        if (marker!="WITNESS" or k not in (1,2,3) or not 0<=b<B
                or len(ids)!=2*k or any(not 0<=i<n for i in ids)):
            raise ArithmeticError("invalid delta collision IDs")
        l,r=ids[:k],ids[k:]
        if (l!=tuple(sorted(set(l))) or r!=tuple(sorted(set(r))) or l==r
                or max(l+r)<m):
            raise ArithmeticError("delta witness needs distinct subsets and a new ID")
        def literal(T):
            return tuple(sum(X[i][c] for i in T)%5 for c in range(d))
        v=literal(l)
        if v!=literal(r) or signature(range(d),v,h)!=b:
            raise ArithmeticError("delta witness is not literal GF5 equality")
        witness=dict(order=k,bucket=b,left=l,right=r)
    else:
        raise ArithmeticError("unknown delta status")
    return dict(status=state,reason=reason,new=new,scanned=scanned,skipped=skipped,
                rows=rows,witness=witness,delta_max=maximum,planned_keys=work,
                delta_key_payload_bytes=None if maximum is None else 32*maximum,
                pair_id_payload_bytes=4*total[1])


def frozen832():
    c=json.loads(CERT.read_text(encoding="utf-8"))
    g,A=frozen()
    I=A+tuple(c["suffix_palette_indices"])
    if (len(I)!=832 or c["prefix_length"]!=832 or c["anchor_length"]!=768
            or c["anchor_assignment_sha256"]!=digest(assignment_text(A))
            or c["assignment_sha256"]!=digest(assignment_text(I))
            or c["source_sha256"]!=digest(geometry_text(g,range(832)))
            or c["full_source_sha256"]!=digest(geometry_text(g))
            or c["sum_counts"]!=list(counts(832))
            or any(digest(assignment_text(I[:int(n)]))!=v for n,v in c["checkpoint_digests"].items())):
        raise ArithmeticError("frozen hosted certificate mismatch")
    record(g,A,I)  # checks literal anchor and palette indices
    return g,A,I


def qualify(checkpoint, directory):
    g,A,I=frozen832()
    full=compile_full(directory); inc=compile_delta(directory)
    base=verify_prefix(full,g,A,directory,180)
    z=delta(inc,geometry_text(g,range(len(I))),A,I,directory)
    final=verify_prefix(full,g,I,directory,180)
    if (z["status"]!="DELTA_VERIFIED" or base["checked"]!=counts(768)
            or final["checked"]!=counts(832)):
        raise ArithmeticError("hosted delta/full comparison failed")
    # Publication uses both full verification and conditional delta comparison;
    # never overwrite an existing checkpoint with a smaller one.
    with writer_lock(checkpoint):
        if Path(checkpoint).exists():
            if load(checkpoint,g,A)!=I:
                raise ValueError("refusing to overwrite existing continuation")
        else:
            atomic_write(checkpoint,encode(record(g,A,I)))
    report={k:v for k,v in z.items() if k!="rows"}
    report.update(prefix_length=len(I),assignment_sha256=digest(assignment_text(I)),
                  full_maximum=final["summary"]["maximum"],full_checked=final["checked"])
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--checkpoint",type=Path,required=True)
    a=p.parse_args()
    with TemporaryDirectory() as work:
        print(json.dumps(qualify(a.checkpoint,work),sort_keys=True))
