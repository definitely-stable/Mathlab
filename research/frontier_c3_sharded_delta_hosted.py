"""Requalify the frozen full 1280 anchor, then qualify a conditional delta to 1344."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import subprocess

from frontier_c3_adaptive_signature_hosted import hosted1152
from frontier_c3_adaptive_signature import schedule as full_schedule
from frontier_c3_w38_shard import identity as full_identity, native as full_native, \
    aggregate as full_aggregate, compile_native as compile_full
from frontier_c3_w38_progressive import extend, compile_native as compile_search
from frontier_c3_compressed_index import geometry_text
from frontier_c3_incremental import assignment_text
from frontier_c3_weighted_shards_hosted import plain
from frontier_c3_sharded_delta import (MAX_N,H,WORKERS,digest,counts,identity,schedule,
                                       native,aggregate,compile_native)

CERT=Path(__file__).resolve().parents[1]/"docs/research/catalog/frontier-2026-c3-w38-1280-receipt.json"


def hosted1280():
    c=json.loads(CERT.read_text(encoding="utf-8"))
    g,A,_=hosted1152()
    I=A+tuple(c["suffix_palette_indices"])
    ident=full_identity(geometry_text(g,range(len(I))),I,5,max_n=1280,max_h=5)
    if (c["scope"]!="FIRST_ORIGINAL_FLAGS_ONLY" or c["anchor_length"]!=1152
            or c["prefix_length"]!=1280 or len(I)!=1280
            or c["anchor_assignment_sha256"]!=digest(assignment_text(A))
            or c["assignment_sha256"]!=ident["assignment_sha256"]
            or c["source_sha256"]!=ident["source_sha256"]
            or c["native_source_sha256"]!=ident["native_source_sha256"]
            or c["sum_counts"]!=list(counts(1280))):
        raise ArithmeticError("invalid original adaptive receipt")
    return g,I,c


def full_anchor(g,A,c,receipts=None,work=None):
    geo=geometry_text(g,range(len(A)))
    p=full_schedule(geo,A)
    q=p["profiles"][-1]
    if p["selected"]!=5 or p["status"]!="PLAN_FEASIBLE":
        raise ArithmeticError("unexpected frozen routing plan")
    kw=dict(h=5,pair_cap=q["caps"]["pairs"],plan_cap=q["caps"]["plan"],max_n=1280,max_h=5)
    if receipts is None:
        exe=compile_full(work)
        receipts=[full_native(exe,geo,A,work,*span,**kw) for span in q["ranges"]]
    result=full_aggregate(geo,A,receipts,ranges=q["ranges"],census_cap=q["census_cap"],**kw)
    if (result["checked"]!=counts(1280) or plain(result["shards"])!=c["shards"]
            or result["max_bucket_keys"]!=c["max_bucket_keys"]):
        raise ArithmeticError("frozen full anchor requalification failed")
    return result,receipts


def prepare(work,target=MAX_N,budget=200_000_000,timeout=180):
    g,A,c=hosted1280()
    if type(target) is not int or not len(A)<=target<=MAX_N:
        raise ValueError("bounded delta target required")
    anchor,receipts=full_anchor(g,A,c,work=work)
    J=A;status="COMPLETE";search=None
    if len(A)<target:
        try:
            q=extend(compile_search(work),g,A,target,budget=budget,timeout=timeout)
        except subprocess.TimeoutExpired:
            status="TIMEOUT_SEARCH"
        else:
            status=q["status"];J=tuple(q["indices"])
            search={k:v for k,v in q.items() if k!="indices"}
    if (not len(A)<=len(J)<=target or J[:len(A)]!=A
            or (status=="COMPLETE")!=(len(J)==target)):
        raise ArithmeticError("invalid monotone candidate")
    return dict(status=status,qualification="UNVERIFIED_CANDIDATE",target=target,
                indices=J,search=search,anchor=anchor,anchor_receipts=receipts,
                plan=schedule(geometry_text(g,range(len(J))),J,len(A)))


def load_candidate(path):
    c=json.loads(Path(path).read_text(encoding="utf-8"))
    g,A,frozen=hosted1280()
    I=tuple(c["indices"])
    if (c["status"]!="COMPLETE" or c["qualification"]!="UNVERIFIED_CANDIDATE"
            or c["target"]!=MAX_N or len(I)!=MAX_N or I[:len(A)]!=A):
        raise ValueError("complete bounded candidate with frozen anchor required")
    geo=geometry_text(g,range(len(I)))
    p=schedule(geo,I,len(A))
    if c["plan"]!=plain(p) or p["status"]!="PLAN_FEASIBLE":
        raise ValueError("foreign, suboptimal or infeasible delta plan")
    return c,g,A,frozen,geo,I,p


def run_shard(work,candidate,worker):
    _,_,A,_,geo,I,p=load_candidate(candidate)
    if type(worker) is not int or not 0<=worker<WORKERS:
        raise ValueError("invalid worker index")
    return native(compile_native(work),geo,I,len(A),work,*p["ranges"][worker])


def qualify(candidate,paths):
    c,g,A,frozen,geo,I,p=load_candidate(candidate)
    anchor,_=full_anchor(g,A,frozen,receipts=c["anchor_receipts"])
    if c["anchor"]!=plain(anchor):
        raise ArithmeticError("transport anchor mismatch")
    receipts=[json.loads(Path(path).read_text(encoding="utf-8")) for path in paths]
    q=aggregate(geo,I,len(A),receipts,anchor=anchor)
    if q["plan"]!=p: raise ArithmeticError("plan mismatch")
    q.update(qualification="CONDITIONAL_SHARDED_DELTA_EXACT",indices=I,search=c["search"],
             anchor=anchor)
    return q


def overlap(work,candidate):
    # The full 1280 anchor is requalified from the two raw full receipts.
    # Its first 1152 are certified by heredity (not an invented full run).
    c,g,A,frozen,_,_,_=load_candidate(candidate)
    full,_=full_anchor(g,A,frozen,receipts=c["anchor_receipts"])
    if c["anchor"]!=plain(full): raise ArithmeticError("transport anchor mismatch")
    m=1152;geo=geometry_text(g,range(len(A)))
    old=dict(status="VERIFIED",checked=counts(m),
             identity=full_identity(geometry_text(g,range(m)),A[:m],4,max_n=1152),
             qualification="HEREDITARY_PREFIX_OF_FULL_1280",parent_identity=full["identity"])
    p=schedule(geo,A,m,k=2)
    exe=compile_native(work)
    receipts=[native(exe,geo,A,m,work,*span) for span in p["ranges"]]
    q=aggregate(geo,A,m,receipts,anchor=old,k=2)
    if q["checked"]!=full["checked"]: raise ArithmeticError("overlap coverage mismatch")
    return dict(status="AGREEMENT",full=full,delta=q,old=old,receipts=receipts)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    sub.add_parser("prepare")
    s=sub.add_parser("shard");s.add_argument("candidate",type=Path);s.add_argument("index",type=int)
    a=sub.add_parser("aggregate");a.add_argument("candidate",type=Path);a.add_argument("receipts",nargs="+",type=Path)
    o=sub.add_parser("overlap");o.add_argument("candidate",type=Path)
    opt=p.parse_args()
    with TemporaryDirectory() as work:
        if opt.command=="prepare": z=prepare(work)
        elif opt.command=="shard": z=run_shard(work,opt.candidate,opt.index)
        elif opt.command=="overlap": z=overlap(work,opt.candidate)
        else: z=qualify(opt.candidate,opt.receipts)
        print(json.dumps(z,sort_keys=True))
