"""Hosted candidate preparation, shard execution and aggregate qualification."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import subprocess

from frontier_c3_w38_1062 import hosted1056
from frontier_c3_w38_progressive import extend, compile_native as compile_search
from frontier_c3_w38_verifier import compile_native as compile_full
from frontier_c3_directed_repair import verify
from frontier_c3_compressed_index import geometry_text
from frontier_c3_incremental import assignment_text
from frontier_c3_w38_shard import (MAX_N,H,RANGES,digest,counts,identity,compile_native,native,aggregate)

ROOT=Path(__file__).resolve().parents[1]
CERT=ROOT/"docs/research/catalog/frontier-2026-c3-w38-1062-receipt.json"


def hosted1062():
    c=json.loads(CERT.read_text(encoding="utf-8"))
    g,A=hosted1056()
    I=A+tuple(c["suffix_palette_indices"])
    if (c["scope"]!="FIRST_ORIGINAL_FLAGS_ONLY" or c["anchor_length"]!=1056
            or c["prefix_length"]!=1062 or len(I)!=1062
            or digest(assignment_text(A))!=c["anchor_assignment_sha256"]
            or digest(assignment_text(I))!=c["assignment_sha256"]
            or digest(geometry_text(g,range(len(I))))!=c["source_sha256"]
            or c["sum_counts"]!=list(counts(len(I)))):
        raise ArithmeticError("invalid original hosted receipt")
    return g,I


def prepare(work,target=MAX_N,budget=200_000_000,timeout=180):
    g,A=hosted1062()
    if type(target) is not int or not len(A)<=target<=MAX_N:
        raise ValueError("invalid bounded target")
    oracle=compile_full(work)
    before=verify(oracle,geometry_text(g,range(len(A))),A,work)
    J=A;status="COMPLETE";search=None
    if len(A)<target:
        exe=compile_search(work)
        try:
            q=extend(exe,g,A,target,budget=budget,timeout=timeout)
        except subprocess.TimeoutExpired:
            status="TIMEOUT_SEARCH"
        else:
            status=q["status"];J=tuple(q["indices"])
            search={k:v for k,v in q.items() if k!="indices"}
    if (not len(A)<=len(J)<=target or J[:len(A)]!=A
            or (status=="COMPLETE")!=(len(J)==target)):
        raise ArithmeticError("invalid monotone candidate")
    geometry=geometry_text(g,range(len(J)))
    return dict(status=status,qualification="UNVERIFIED_CANDIDATE",target=target,
                old_checked=before,anchor_assignment_sha256=digest(assignment_text(A)),
                identity=identity(geometry,J,H),indices=J,search=search)


def load_candidate(path):
    c=json.loads(Path(path).read_text(encoding="utf-8"))
    g,A=hosted1062()
    I=tuple(c["indices"])
    # The candidate is not a trusted proof; all equality checks happen in workers.
    if (c["qualification"]!="UNVERIFIED_CANDIDATE" or c["target"]!=MAX_N
            or c["status"]!="COMPLETE" or len(I)!=MAX_N or I[:len(A)]!=A
            or c["anchor_assignment_sha256"]!=digest(assignment_text(A))
            or c["old_checked"]!=list(counts(len(A)))):
        raise ValueError("complete bounded candidate with frozen anchor required")
    geometry=geometry_text(g,range(len(I)))
    if c["identity"]!=identity(geometry,I,H):
        raise ValueError("candidate identity mismatch")
    return c,geometry,I


def run_shard(work,candidate,shard):
    _,geometry,I=load_candidate(candidate)
    if type(shard) is not int or not 0<=shard<len(RANGES):
        raise ValueError("invalid shard index")
    return native(compile_native(work),geometry,I,work,*RANGES[shard])


def qualify(candidate,paths):
    c,geometry,I=load_candidate(candidate)
    z=aggregate(geometry,I,[json.loads(Path(p).read_text(encoding="utf-8")) for p in paths])
    z.update(indices=I,anchor_assignment_sha256=c["anchor_assignment_sha256"],
             qualification="FULL_SHARDED_EXACT",search=c["search"])
    return z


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
