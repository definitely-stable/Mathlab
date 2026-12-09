"""Reach the exact last prefix permitted by the existing 200M total-sum gate."""
from pathlib import Path
from tempfile import TemporaryDirectory
from math import comb
import json
import subprocess

from frontier_c3_w38_1056 import hosted1032, digest, counts
from frontier_c3_incremental import assignment_text
from frontier_c3_compressed_index import geometry_text
from frontier_c3_w38_progressive import extend, compile_native as compile_search
from frontier_c3_directed_repair import verify, compile_full

MAX_TARGET=1062
SUM_CAP=200_000_000
CERT=Path(__file__).resolve().parents[1]/"docs/research/catalog/frontier-2026-c3-w38-1056-receipt.json"


def hosted1056():
    c=json.loads(CERT.read_text(encoding="utf-8"))
    g,A=hosted1032()
    I=A+tuple(c["suffix_palette_indices"])
    if (c["scope"]!="FIRST_ORIGINAL_FLAGS_ONLY" or c["anchor_length"]!=1032
            or c["prefix_length"]!=1056 or len(I)!=1056
            or any(type(j) is not int or not 0<=j<51 for j in I)
            or digest(assignment_text(A))!=c["anchor_assignment_sha256"]
            or [q["n"] for q in c["checkpoints"]]!=[1040,1056]):
        raise ArithmeticError("invalid hosted receipt")
    for q in c["checkpoints"]:
        n=q["n"]
        if (q["counts"]!=list(counts(n)) or q["assignment"]!=digest(assignment_text(I[:n]))
                or q["source"]!=digest(geometry_text(g,range(n)))):
            raise ArithmeticError("invalid original checkpoint identity")
    return g,I


def advance(work,target=MAX_TARGET,budget=200_000_000,timeout=90):
    g,A=hosted1056()
    if type(target) is not int or not len(A)<=target<=MAX_TARGET:
        raise ValueError("target outside existing full-sum envelope")
    oracle=compile_full(work);exe=compile_search(work)
    before=verify(oracle,geometry_text(g,range(len(A))),A,work)
    J=A;status="COMPLETE";search=None
    if len(A)<target:
        try:
            q=extend(exe,g,A,target,budget=budget,timeout=timeout)
        except subprocess.TimeoutExpired:
            status="TIMEOUT_SEARCH"
        else:
            status=q["status"]; J=tuple(q["indices"])
            search={k:v for k,v in q.items() if k!="indices"}
    if (not len(A)<=len(J)<=target or J[:len(A)]!=A
            or (status=="COMPLETE")!=(len(J)==target)):
        raise ArithmeticError("invalid monotone continuation")
    geo=geometry_text(g,range(len(J)))
    after=before if J==A else verify(oracle,geo,J,work)
    return dict(status=status,target=target,old_length=len(A),prefix_length=len(J),
                old_checked=before,checked=after,indices=J,search=search,
                source_sha256=digest(geo),assignment_sha256=digest(assignment_text(J)),
                anchor_assignment_sha256=digest(assignment_text(A)),
                total_sum_cap=SUM_CAP)


if __name__=="__main__":
    with TemporaryDirectory() as work:
        print(json.dumps(advance(work),sort_keys=True))
