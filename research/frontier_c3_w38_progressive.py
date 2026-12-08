"""Strict prefix continuation and verification of the frozen W38-768 certificate."""
from hashlib import sha256
from pathlib import Path
from math import comb
import json
import subprocess

from frontier_c3_compressed_index import certificate as compressed, geometry_text, w38_model
from frontier_c3_incremental import assignment_text
from frontier_c3_multi_pivot import compile_native
from frontier_c3_w38_verifier import native as verify

CERT=Path(__file__).resolve().parents[1]/"docs/research/catalog/frontier-2026-c3-w38-progressive.json"


def certificate():
    return json.loads(CERT.read_text(encoding="utf-8"))


def frozen():
    c=certificate()
    base=tuple(compressed()["w38_prefix"]["palette_indices"])
    I=base+tuple(c["suffix_palette_indices"])
    g=w38_model()
    def digest(s): return sha256(s.encode("ascii")).hexdigest()
    if (len(base)!=425 or c["base_prefix_length"]!=425 or c["prefix_length"]!=768
            or len(I)!=768 or c["total_original_flags"]!=len(g["flags"])
            or c["ambient"]!=g["aP"]+g["aL"] or c["kind"]!="W38" or c["scheme"]!="correlated"
            or c["scope"]!="FIRST_ORIGINAL_FLAGS_ONLY"
            or digest(assignment_text(base))!=c["base_assignment_sha256"]
            or digest(assignment_text(I))!=c["assignment_sha256"]
            or digest(geometry_text(g,range(768)))!=c["source_sha256"]
            or digest(assignment_text(I[:512]))!=c["checkpoint512"]["assignment_sha256"]
            or digest(geometry_text(g,range(512)))!=c["checkpoint512"]["source_sha256"]
            or tuple(c["sum_counts"])!=tuple(comb(768,k) for k in range(4))):
        raise ArithmeticError("frozen prefix identity or digest mismatch")
    return g,I


def extend(program,model,prefix,target,budget=1_000_000_000,timeout=180,mode="multi"):
    """Extend a separately certified contiguous prefix, never skip an owner.

    Work-budget UNKNOWN returns the complete accepted prefix. Process timeout
    raises and returns no new checkpoint. The caller retains its old prefix.
    """
    I=tuple(prefix)
    if (type(target) is not int or not 1<=target<=len(model["flags"])
            or len(I)>target or any(type(j) is not int or not 0<=j<51 for j in I)
            or type(budget) is not int or not 0<=budget<2**64 or mode not in ("base","multi")):
        raise ValueError("valid contiguous prefix and target required")
    geo=geometry_text(model,range(target))
    lines=geo.splitlines()
    data=lines[0]+f" {model['aP']}\n"+"\n".join(lines[1:])+"\n"+str(len(I))+"\n"+assignment_text(I)
    p=subprocess.run([str(program),"extend",mode,str(budget)],input=data,check=True,
                     timeout=timeout,capture_output=True,text=True)
    lines=p.stdout.splitlines()
    if len(lines)!=2:
        raise ArithmeticError("invalid extension output")
    head=lines[0].split()
    if len(head)!=9 or head[0] not in ("COMPLETE","UNKNOWN","BLOCKED"):
        raise ArithmeticError("invalid extension status")
    names=("processed","work","targets","visits","lookups","typed_reject","pair_pivot","pair_gate")
    z=dict(zip(names,map(int,head[1:])))
    A=tuple(map(int,lines[1].split()))
    n=z["processed"]
    if (len(A)!=target or not len(I)<=n<=target or A[:len(I)]!=I
            or any(not 0<=j<51 for j in A[:n]) or any(j!=-1 for j in A[n:])
            or any(v<0 for v in z.values()) or (head[0]=="COMPLETE")!=(n==target)
            or z["work"]!=z["targets"]+z["visits"]+z["pair_gate"] or z["work"]>budget
            or z["lookups"]+z["typed_reject"]>z["visits"] or z["pair_pivot"]>z["targets"]
            or (head[0]=="UNKNOWN" and z["work"]!=budget)
            or (mode=="base" and (z["typed_reject"] or z["pair_pivot"]))):
        raise ArithmeticError("invalid strict-prefix or work ledger")
    return dict(z,status=head[0],indices=A[:n],next_owner=n if n<target else None)


def verify_frozen(program,directory):
    g,I=frozen()
    z=verify(program,geometry_text(g,range(len(I))),I,directory,h=4,
             bucket_cap=125_000,sum_cap=76_000_000,pair_cap=300_000,plan_cap=500_000)
    if (z["status"]!="VERIFIED" or z["checked"]!=(768,294528,75202816)
            or z["summary"]["maximum"]!=(6,526,121185)):
        raise ArithmeticError("frozen W38-768 verification failed")
    return z
