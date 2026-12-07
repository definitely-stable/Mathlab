"""Typed multi-pivot exact search adapter and independent structural bounds."""
from math import comb
from pathlib import Path
import shutil
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector

HERE=Path(__file__).resolve().parent


def residual_weights(target,column,split):
    """Literal typed residual weights and exact intersection identity."""
    t,e=tuple(target),tuple(column)
    if (len(t)!=len(e) or type(split) is not int or not 2<=split<=len(t)-2
            or any(type(v) is not int or not 0<=v<5 for v in t+e)):
        raise ValueError("valid typed GF5 vectors required")
    out=[]
    for a,b in ((0,split),(split,len(t))):
        w=sum(bool(t[c]) for c in range(a,b))
        s=sum(bool(e[c]) for c in range(a,b))
        u=sum(bool(t[c] and e[c]) for c in range(a,b))
        z=sum(bool(e[c] and t[c]==e[c]) for c in range(a,b))
        if s!=2:
            raise ValueError("two nonzero coefficients per type required")
        direct=sum((t[c]-e[c])%5!=0 for c in range(a,b))
        if direct!=w+2-u-z:
            raise ArithmeticError("typed weight identity")
        out.append(direct)
    return tuple(out)


def covers_four(supports,required):
    """Three columns covering four coordinates imply one double-cover pivot."""
    S=tuple(frozenset(s) for s in supports);R=frozenset(required)
    if len(S)!=3 or len(R)!=4 or not R<=set().union(*S):
        raise ValueError("three supports covering four distinct coordinates required")
    return tuple(i for i,s in enumerate(S) if len(s&R)>=2)


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:
        raise RuntimeError("g++ required; no skipped verification")
    out=Path(directory)/"multi_pivot"
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/"frontier_c3_multi_pivot.cpp"),"-o",str(out)],
                   check=True,timeout=60,capture_output=True,text=True)
    return out


def native(program,dim,split,supports,mode="multi",budget=2_000_000_000,
           prefix=None,pattern=None,timeout=180):
    """Query on externally certified prefix, or exact whole construction.

    A query returns allowed=True/False only when COMPLETE. UNKNOWN is
    an interrupted decision; frozen prefix must already be collision-free.
    """
    S=tuple(tuple(s) for s in supports)
    if (type(dim) is not int or not 4<=dim<=128 or type(split) is not int or not 2<=split<=dim-2
            or not 1<=len(S)<=5265 or mode not in ("base","multi")
            or type(budget) is not int or not 0<=budget<2**64
            or len(set(map(frozenset,S)))!=len(S)):
        raise ValueError("bounded typed instance required")
    for s in S:
        _vector(dim,s,palette()[0])
        if not (s[0]<split and s[1]<split and s[2]>=split and s[3]>=split):
            raise ValueError("two coordinates per type in original slot order required")
    data=f"{len(S)} {dim} {split}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)
    scope="construct"
    if prefix is not None:
        scope="query";prefix=tuple(prefix)
        if (len(prefix)!=len(S)-1 or any(type(j) is not int or not 0<=j<51 for j in prefix)
                or type(pattern) is not int or not 0<=pattern<51):
            raise ValueError("frozen valid prefix and one query pattern required")
        data+=" ".join(map(str,prefix+(pattern,)))+"\n"
    elif pattern is not None:
        raise ValueError("query pattern requires prefix")
    z=subprocess.run([str(program),scope,mode,str(budget)],input=data,check=True,timeout=timeout,
                     capture_output=True,text=True)
    lines=z.stdout.splitlines()
    if len(lines)!=2:
        raise ArithmeticError("invalid native ledger")
    head=lines[0].split()
    if len(head)!=9 or head[0] not in ("COMPLETE","UNKNOWN"):
        raise ArithmeticError("invalid native status")
    names=("processed","work","targets","visits","lookups","typed_reject","pair_pivot","pair_gate")
    out=dict(zip(names,map(int,head[1:])))
    I=tuple(map(int,lines[1].split()));n=len(S)
    if (len(I)!=n or any(not -1<=j<51 for j in I) or any(v<0 for v in out.values())
            or not 0<=out["processed"]<=n or any(j!=-1 for j in I[out["processed"]:])
            or (head[0]=="COMPLETE")!=(out["processed"]==n)
            or out["work"]!=out["targets"]+out["visits"]+out["pair_gate"] or out["work"]>budget
            or out["lookups"]+out["typed_reject"]>out["visits"] or out["pair_pivot"]>out["targets"]
            or (mode=="base" and (out["typed_reject"] or out["pair_pivot"]))):
        raise ArithmeticError("invalid work ledger")
    allowed=None
    if prefix is not None:
        if I[:-1]!=prefix or out["processed"]<n-1 or I[-1] not in (-1,pattern):
            raise ArithmeticError("frozen query prefix mutated")
        if head[0]=="COMPLETE":
            allowed=I[-1]==pattern
    return dict(out,status=head[0],indices=I,allowed=allowed,accepted=sum(j>=0 for j in I),
                pair_keys=comb(sum(j>=0 for j in I),2))
