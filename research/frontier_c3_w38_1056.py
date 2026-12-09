"""Freeze the audited #889 W38-1032 and bounded full-verified continuation."""
from hashlib import sha256
from pathlib import Path
from math import comb
from tempfile import TemporaryDirectory
import argparse
import json
import subprocess

from frontier_c3_single_repair import hosted1024
from frontier_c3_compressed_index import geometry_text
from frontier_c3_incremental import assignment_text
from frontier_c3_w38_progressive import extend, compile_native as compile_search
from frontier_c3_w38_verifier import native as full, compile_native as compile_full

MAX_TARGET=1056
CERT=Path(__file__).resolve().parents[1]/"docs/research/catalog/frontier-2026-c3-w38-1032-receipt.json"


def digest(s):
    return sha256(s.encode("ascii")).hexdigest()


def counts(n):
    return tuple(comb(n,k) for k in (1,2,3))


def hosted1032():
    c=json.loads(CERT.read_text(encoding="utf-8"))
    g,A=hosted1024()
    I=A+tuple(c["suffix_palette_indices"])
    if (c["scope"]!="FIRST_ORIGINAL_FLAGS_ONLY" or c["anchor_length"]!=1024
            or c["prefix_length"]!=1032 or len(I)!=1032
            or any(type(j) is not int or not 0<=j<51 for j in I)
            or digest(assignment_text(A))!=c["anchor_assignment_sha256"]
            or digest(assignment_text(I))!=c["assignment_sha256"]
            or digest(geometry_text(g,range(1032)))!=c["source_sha256"]
            or c["sum_counts"]!=list(counts(1032))):
        raise ArithmeticError("invalid original hosted receipt")
    return g,I


def checked(oracle,g,I,work):
    n=len(I)
    z=full(oracle,geometry_text(g,range(n)),I,work,h=4,bucket_cap=500_000,
           sum_cap=200_000_000,pair_cap=comb(MAX_TARGET,2),
           plan_cap=625*MAX_TARGET,timeout=180)
    if z["status"]!="VERIFIED" or z["checked"]!=counts(n):
        raise ArithmeticError("full independent certificate required: "+z["status"])
    return z["checked"]


def load_previous(path,g,A,target):
    # File is a transport receipt, not a proof of uniqueness.
    c=json.loads(Path(path).read_text(encoding="utf-8"))
    I=tuple(c["indices"]); n=len(I)
    if (not len(A)<=n<=target<=MAX_TARGET or I[:len(A)]!=A
            or any(type(j) is not int or not 0<=j<51 for j in I)
            or c["prefix_length"]!=n or c["checked"]!=list(counts(n))
            or c["anchor_assignment_sha256"]!=digest(assignment_text(A))
            or c["assignment_sha256"]!=digest(assignment_text(I))
            or c["source_sha256"]!=digest(geometry_text(g,range(n)))):
        raise ValueError("invalid or rolled-back previous receipt")
    return I


def advance(work,target,previous=None,budget=200_000_000,timeout=90):
    g,A=hosted1032()
    if type(target) is not int or not len(A)<=target<=MAX_TARGET:
        raise ValueError("bounded target required")
    I=A if previous is None else load_previous(previous,g,A,target)
    exe=compile_search(work);oracle=compile_full(work)
    before=checked(oracle,g,I,work)
    J=I;status="COMPLETE";search=None
    if len(I)<target:
        try:
            z=extend(exe,g,I,target,budget=budget,timeout=timeout)
        except subprocess.TimeoutExpired:
            status="TIMEOUT_SEARCH"
        else:
            status=z["status"];J=tuple(z["indices"])
            search={k:v for k,v in z.items() if k!="indices"}
    if not len(I)<=len(J)<=target or J[:len(I)]!=I or (status=="COMPLETE")!=(len(J)==target):
        raise ArithmeticError("invalid continuation")
    after=before if J==I else checked(oracle,g,J,work)
    return dict(status=status,target=target,old_length=len(I),prefix_length=len(J),
                old_checked=before,checked=after,indices=J,search=search,
                anchor_assignment_sha256=digest(assignment_text(A)),
                source_sha256=digest(geometry_text(g,range(len(J)))),
                assignment_sha256=digest(assignment_text(J)))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--target",type=int,required=True)
    p.add_argument("--previous",type=Path)
    a=p.parse_args()
    with TemporaryDirectory() as work:
        print(json.dumps(advance(work,a.target,a.previous),sort_keys=True))
