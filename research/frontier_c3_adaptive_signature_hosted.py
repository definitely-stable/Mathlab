"""Frozen 1152 anchor, bounded staged extension and adaptive exact verification."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import subprocess

from frontier_c3_weighted_shards_hosted import hosted1088, plain
from frontier_c3_weighted_shards import schedule as old_schedule
from frontier_c3_w38_progressive import extend, compile_native as compile_search
from frontier_c3_compressed_index import geometry_text
from frontier_c3_incremental import assignment_text
from frontier_c3_w38_shard import digest, counts, identity, native, aggregate, compile_native
from frontier_c3_adaptive_signature import schedule, MAX_N, MAX_H, WORKERS, PAIR_CAP, PLAN_CAP

CERT=Path(__file__).resolve().parents[1]/"docs/research/catalog/frontier-2026-c3-w38-1152-receipt.json"
STAGES=(1216,1280)


def hosted1152():
    c=json.loads(CERT.read_text(encoding="utf-8"))
    g,A,_=hosted1088()
    I=A+tuple(c["suffix_palette_indices"])
    ident=identity(geometry_text(g,range(len(I))),I,4,max_n=1152)
    if (c["scope"]!="FIRST_ORIGINAL_FLAGS_ONLY" or c["anchor_length"]!=1088
            or c["prefix_length"]!=1152 or len(I)!=1152
            or c["anchor_assignment_sha256"]!=digest(assignment_text(A))
            or c["assignment_sha256"]!=ident["assignment_sha256"]
            or c["source_sha256"]!=ident["source_sha256"]
            or c["native_source_sha256"]!=ident["native_source_sha256"]
            or c["sum_counts"]!=list(counts(1152))):
        raise ArithmeticError("invalid original weighted receipt")
    return g,I,c


def prepare(work,target=MAX_N,budget=200_000_000,timeout=180):
    g,A,c=hosted1152()
    if type(target) is not int or target not in (1152,)+STAGES:
        raise ValueError("bounded staged target required")
    oldgeo=geometry_text(g,range(len(A)))
    exe=compile_native(work)
    p=old_schedule(oldgeo,A)
    z=[native(exe,oldgeo,A,work,*span,**dict(h=4,pair_cap=p["caps"]["pairs"],
              plan_cap=p["caps"]["plan"],max_n=1152)) for span in p["ranges"]]
    old=aggregate(oldgeo,A,z,ranges=p["ranges"],h=4,pair_cap=p["caps"]["pairs"],
                  plan_cap=p["caps"]["plan"],max_n=1152)
    if (old["checked"]!=counts(1152) or plain(old["shards"])!=c["shards"]
            or old["max_bucket_keys"]!=c["max_bucket_keys"]):
        raise ArithmeticError("frozen 1152 full requalification failed")
    J=A;status="COMPLETE";search=[]
    if target>len(A):
        search_exe=compile_search(work)
        for t in STAGES:
            if t>target: break
            before=J
            try:
                q=extend(search_exe,g,before,t,budget=budget,timeout=timeout)
            except subprocess.TimeoutExpired:
                status="TIMEOUT_SEARCH";search.append(dict(target=t,status=status));break
            status=q["status"];J=tuple(q["indices"])
            if (not len(before)<=len(J)<=t or J[:len(before)]!=before
                    or (status=="COMPLETE")!=(len(J)==t)):
                raise ArithmeticError("invalid staged monotone extension")
            search.append(dict(target=t,**{k:v for k,v in q.items() if k!="indices"}))
            if status!="COMPLETE": break
    if J[:len(A)]!=A or (status=="COMPLETE")!=(len(J)==target):
        raise ArithmeticError("invalid final monotone candidate")
    geo=geometry_text(g,range(len(J)))
    return dict(status=status,qualification="UNVERIFIED_CANDIDATE",target=target,
                anchor_assignment_sha256=digest(assignment_text(A)),old_checked=old["checked"],
                indices=J,search=search,plan=schedule(geo,J))


def load_candidate(path):
    c=json.loads(Path(path).read_text(encoding="utf-8"))
    g,A,_=hosted1152()
    I=tuple(c["indices"])
    if (c["status"]!="COMPLETE" or c["qualification"]!="UNVERIFIED_CANDIDATE"
            or c["target"]!=MAX_N or len(I)!=MAX_N or I[:len(A)]!=A
            or c["anchor_assignment_sha256"]!=digest(assignment_text(A))
            or c["old_checked"]!=list(counts(len(A)))):
        raise ValueError("complete bounded candidate with frozen anchor required")
    geo=geometry_text(g,range(len(I)))
    p=schedule(geo,I)
    if c["plan"]!=plain(p) or p["status"]!="PLAN_FEASIBLE" or p["selected"]!=5:
        raise ValueError("foreign, suboptimal or infeasible adaptive plan")
    return c,geo,I,p


def run_shard(work,candidate,worker):
    _,geo,I,p=load_candidate(candidate)
    if type(worker) is not int or not 0<=worker<WORKERS:
        raise ValueError("invalid worker index")
    q=p["profiles"][-1]
    return native(compile_native(work),geo,I,work,*q["ranges"][worker],h=q["h"],
                  pair_cap=PAIR_CAP,plan_cap=PLAN_CAP,max_n=MAX_N,max_h=MAX_H)


def qualify(candidate,paths):
    c,geo,I,p=load_candidate(candidate)
    q=p["profiles"][-1]
    receipts=[json.loads(Path(path).read_text(encoding="utf-8")) for path in paths]
    a=aggregate(geo,I,receipts,ranges=q["ranges"],h=q["h"],pair_cap=PAIR_CAP,
                plan_cap=PLAN_CAP,max_n=MAX_N,max_h=MAX_H,census_cap=q["census_cap"])
    if (a["max_shard_sums"]!=q["optimal_max_sums"] or a["max_bucket_keys"]!=q["max_bucket_keys"]
            or a["checked"]!=q["checked"]):
        raise ArithmeticError("verified coverage differs from adaptive exact plan")
    a.update(qualification="FULL_ADAPTIVE_SHARDED_EXACT",indices=I,search=c["search"],
             anchor_assignment_sha256=c["anchor_assignment_sha256"],plan=p)
    return a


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
