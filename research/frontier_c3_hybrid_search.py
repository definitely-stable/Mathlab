"""Hybrid exact prefix construction: deterministic work ledger and native adapter."""
from math import comb
from pathlib import Path
import shutil
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector

HERE=Path(__file__).resolve().parent


def priority(order):
    z=tuple(order)
    if len(z)!=51 or any(type(j) is not int or not 0<=j<51 for j in z) or len(set(z))!=51:
        raise ValueError("exact permutation of 51 palette IDs required")
    return z


def schedule(order,forbidden,cost,batch_cost,threshold=2):
    """Independent arithmetic model of a completed-query credit schedule.

    costs are direct full individual-query costs in the SAME persistent
    index traversal order, not measured durations. batch_cost includes
    projection construction and all charged visits. This is not a solver.
    """
    order=priority(order)
    F=tuple(forbidden)
    if len(set(F))!=len(F) or any(type(j) is not int or not 0<=j<51 for j in F):
        raise ValueError("valid forbidden palette IDs required")
    F=set(F)
    cost=tuple(cost)
    if len(cost)!=51 or any(type(v) is not int or v<0 for v in cost):
        raise ValueError("51 nonnegative direct work counts required")
    if type(batch_cost) is not int or batch_cost<0 or type(threshold) is not int or not 1<=threshold<=51:
        raise ValueError("nonnegative batch cost and threshold 1..51 required")
    d=b=trials=started=completed=resumes=0
    selected=next((j for j in order if j not in F),-1)
    pure=sum(cost[j] for j in order[:order.index(selected)+1]) if selected>=0 else sum(cost)
    for j in order:
        d+=cost[j];trials+=1
        if j not in F:
            break
        if threshold<=trials<51:
            started=1;resumes+=1
            b=min(batch_cost,d)
            if b==batch_cost:
                completed=1;break
    if b>d or d+b>min(2*pure,pure+batch_cost):
        raise ArithmeticError("credit invariant")
    return dict(selected=selected,direct=d,batch=b,trials=trials,started=started,
                completed=completed,resumes=resumes,pure_direct=pure,pure_batch=batch_cost)


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:
        raise RuntimeError("g++ required; no skipped verification")
    exe=Path(directory)/"hybrid"
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/"frontier_c3_hybrid_search.cpp"),"-o",str(exe)],
                   check=True,timeout=60,capture_output=True,text=True)
    return exe


def native(program,dim,supports,mode="hybrid",threshold=2,budget=2_000_000_000,
           prefix=None,order=None):
    """Exact query on an externally certified prefix, or whole construction.

    UNKNOWN never marks an unprocessed owner as an infeasible one.
    """
    S=tuple(tuple(s) for s in supports)
    if (type(dim) is not int or not 4<=dim<=128 or not 1<=len(S)<=5265
            or mode not in ("direct","batch","hybrid") or type(threshold) is not int
            or not 1<=threshold<=51 or type(budget) is not int or not 0<=budget<2**64):
        raise ValueError("bounded native query required")
    if len(set(map(frozenset,S)))!=len(S):
        raise ValueError("distinct original supports required")
    for s in S:
        _vector(dim,s,palette()[0])
    data=f"{len(S)} {dim}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)
    scope="construct"
    if prefix is not None:
        scope="query"
        prefix=tuple(prefix)
        if len(prefix)!=len(S)-1 or any(type(j) is not int or not 0<=j<51 for j in prefix):
            raise ValueError("full certified old prefix required")
        order=priority(range(51) if order is None else order)
        data+=" ".join(map(str,prefix))+"\n"+" ".join(map(str,order))+"\n"
    elif order is not None:
        raise ValueError("explicit priority only for frozen query")
    z=subprocess.run([str(program),scope,mode,str(threshold),str(budget)],input=data,
                     check=True,timeout=180,capture_output=True,text=True)
    lines=z.stdout.splitlines()
    if len(lines)!=2:
        raise ArithmeticError("invalid native ledger lines")
    head=lines[0].split()
    if len(head)!=9 or head[0] not in ("COMPLETE","UNKNOWN"):
        raise ArithmeticError("invalid native ledger")
    names=("processed","accepted","direct","batch","trials","started","completed","resumes")
    out=dict(zip(names,map(int,head[1:])))
    I=tuple(map(int,lines[1].split()))
    n=len(S)
    if (len(I)!=n or any(not -1<=j<51 for j in I) or any(v<0 for v in out.values())
            or not 0<=out["processed"]<=n or any(j!=-1 for j in I[out["processed"]:])
            or out["accepted"]!=sum(j>=0 for j in I)
            or (head[0]=="COMPLETE")!=(out["processed"]==n)
            or out["direct"]+out["batch"]>budget
            or not out["completed"]<=out["started"]<=out["resumes"]
            or (mode=="hybrid" and out["batch"]>out["direct"])
            or (mode=="direct" and any(out[k] for k in ("batch","started","completed","resumes")))
            or (mode=="batch" and (out["direct"] or out["trials"]))):
        raise ArithmeticError("invalid work or prefix invariant")
    if prefix is not None and (I[:-1]!=prefix or out["processed"]<n-1):
        raise ArithmeticError("frozen prefix mutated")
    return dict(out,status=head[0],indices=I,work=out["direct"]+out["batch"],
                pair_keys=comb(out["accepted"],2),
                selected=I[-1] if scope=="query" and head[0]=="COMPLETE" else None)
