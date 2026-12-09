"""Frozen 1088 anchor, exact weighted plan and full distributed 1152 qualification."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import subprocess

from frontier_c3_w38_shard_hosted import hosted1062
from frontier_c3_w38_progressive import extend, compile_native as compile_search
from frontier_c3_compressed_index import geometry_text
from frontier_c3_incremental import assignment_text
from frontier_c3_w38_shard import (digest, counts, identity, native, aggregate,
                                   compile_native, RANGES, BUCKET_CAP, SHARD_SUM_CAP)
from frontier_c3_weighted_shards import schedule, MAX_N, H, WORKERS, PAIR_CAP, PLAN_CAP

CERT=Path(__file__).resolve().parents[1]/"docs/research/catalog/frontier-2026-c3-w38-1088-receipt.json"


def plain(x):
    return json.loads(json.dumps(x))


def hosted1088():
    c=json.loads(CERT.read_text(encoding="utf-8"))
    g,A=hosted1062()
    I=A+tuple(c["suffix_palette_indices"])
    geo=geometry_text(g,range(len(I)))
    ident=identity(geo,I,H)
    if (c["scope"]!="FIRST_ORIGINAL_FLAGS_ONLY" or c["anchor_length"]!=1062
            or c["prefix_length"]!=1088 or len(I)!=1088
            or c["anchor_assignment_sha256"]!=digest(assignment_text(A))
            or c["assignment_sha256"]!=ident["assignment_sha256"]
            or c["source_sha256"]!=ident["source_sha256"]
            or c["native_source_sha256"]!=ident["native_source_sha256"]
            or c["sum_counts"]!=list(counts(1088))):
        raise ArithmeticError("invalid original sharded receipt")
    return g,I,c


def prepare(work,target=MAX_N,budget=200_000_000,timeout=180):
    g,A,c=hosted1088()
    if type(target) is not int or not len(A)<=target<=MAX_N:
        raise ValueError("bounded target required")
    oldgeo=geometry_text(g,range(len(A)))
    exe=compile_native(work)
    receipts=[native(exe,oldgeo,A,work,*span) for span in RANGES]
    old=aggregate(oldgeo,A,receipts)
    if (old["checked"]!=counts(1088) or plain(old["shards"])!=c["shards"]
            or old["max_bucket_keys"]!=c["max_bucket_keys"]):
        raise ArithmeticError("frozen receipt full requalification failed")
    oldplan=schedule(oldgeo,A)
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
    geo=geometry_text(g,range(len(J)))
    return dict(status=status,qualification="UNVERIFIED_CANDIDATE",target=target,
                anchor_assignment_sha256=digest(assignment_text(A)),old_checked=old["checked"],
                anchor_plan=oldplan,indices=J,search=search,plan=schedule(geo,J))


def load_candidate(path):
    c=json.loads(Path(path).read_text(encoding="utf-8"))
    g,A,_=hosted1088()
    I=tuple(c["indices"])
    if (c["status"]!="COMPLETE" or c["qualification"]!="UNVERIFIED_CANDIDATE"
            or c["target"]!=MAX_N or len(I)!=MAX_N or I[:len(A)]!=A
            or c["anchor_assignment_sha256"]!=digest(assignment_text(A))
            or c["old_checked"]!=list(counts(len(A)))):
        raise ValueError("complete bounded candidate with frozen anchor required")
    geo=geometry_text(g,range(len(I)))
    expected=schedule(geo,I)
    if c["plan"]!=plain(expected) or expected["status"]!="PLAN_FEASIBLE":
        raise ValueError("foreign, suboptimal or infeasible schedule")
    return c,geo,I,expected


def run_shard(work,candidate,worker):
    _,geo,I,p=load_candidate(candidate)
    if type(worker) is not int or not 0<=worker<WORKERS:
        raise ValueError("invalid worker index")
    return native(compile_native(work),geo,I,work,*p["ranges"][worker],h=H,
                  pair_cap=PAIR_CAP,plan_cap=PLAN_CAP,max_n=MAX_N)


def qualify(candidate,paths):
    c,geo,I,p=load_candidate(candidate)
    receipts=[json.loads(Path(path).read_text(encoding="utf-8")) for path in paths]
    q=aggregate(geo,I,receipts,ranges=p["ranges"],h=H,pair_cap=PAIR_CAP,
                plan_cap=PLAN_CAP,max_n=MAX_N)
    if (q["max_shard_sums"]!=p["optimal_max_sums"] or q["max_bucket_keys"]!=p["max_bucket_keys"]
            or q["checked"]!=p["checked"]):
        raise ArithmeticError("verified coverage differs from exact optimal plan")
    q.update(qualification="FULL_WEIGHTED_SHARDED_EXACT",indices=I,search=c["search"],
             anchor_assignment_sha256=c["anchor_assignment_sha256"],plan=p)
    return q


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    sub.add_parser("prepare")
    s=sub.add_parser("shard");s.add_argument("candidate",type=Path);s.add_argument("index",type=int)
    a=sub.add_parser("aggregate");a.add_argument("candidate",type=Path);a.add_argument("receipts",nargs="+",type=Path)
    opt=p.parse_args()
    with TemporaryDirectory() as work:
        if opt.command=="prepare": z=prepare(work)
        elif opt.command=="shard": z=run_shard(work,opt.candidate,opt.index)
        else: z=qualify(opt.candidate,opt.receipts)
        print(json.dumps(z,sort_keys=True))
