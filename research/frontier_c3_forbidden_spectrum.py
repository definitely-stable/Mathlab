"""C3: exact per-pattern disjoint trade spectrum, conditional on a certified prefix."""
from math import comb
from pathlib import Path
import shutil
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector

HERE=Path(__file__).resolve().parent


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:
        raise RuntimeError("g++ required; no skipped verification")
    exe=Path(directory)/"spectrum"
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",
                    str(HERE/"frontier_c3_forbidden_spectrum.cpp"),"-o",str(exe)],
                   check=True,timeout=60,capture_output=True,text=True)
    return exe


def spectrum(program,dim,supports,indices,budget=1_000_000_000,timeout=180):
    """Complete M2/M3 counts for each of 51 patterns, no triple dictionary.

    Last support is the new owner; original IDs are consecutive, not orbits.
    Prefix uniqueness through order three must be certified independently.
    A budget stop has no spectrum; partial counts never establish an allowed value.
    """
    S=tuple(tuple(s) for s in supports); I=tuple(indices); n=len(I)
    if (type(dim) is not int or not 4<=dim<=128 or not 1<=len(S)<=5265
            or n!=len(S)-1 or any(type(j) is not int or not 0<=j<51 for j in I)
            or type(budget) is not int or not 0<=budget<2**64):
        raise ValueError("bounded literal certified prefix required")
    if len(set(map(frozenset,S)))!=len(S):
        raise ValueError("distinct supports required")
    P=palette()
    for s in S:
        _vector(dim,s,P[0])
    data=f"{len(S)} {dim}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)+" ".join(map(str,I))+"\n"
    z=subprocess.run([str(program),str(budget)],input=data,check=True,timeout=timeout,
                     capture_output=True,text=True)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:
        return dict(status="UNKNOWN",counts=None,forbidden=None,allowed=None)
    head=lines[0].split() if lines else []
    if len(head)!=7 or head[0]!="COMPLETE":
        raise ArithmeticError("invalid native spectrum header")
    count,keys,max_fibre,visits,lookups,fibres=map(int,head[1:])
    if not (0<=count<=51 and 0<=keys<=comb(n,2) and 0<=max_fibre<=125
            and 0<=lookups<=visits and 0<=visits+fibres<=budget and len(lines)==count+1):
        raise ArithmeticError("invalid native work ledger")
    cols=[_vector(dim,s,P[j]) for s,j in zip(S,I)]
    counts=[(0,0)]*51; witnesses={}
    for line in lines[1:]:
        j,m2,m3,k,*ids=map(int,line.split())
        if not (0<=j<51 and j not in witnesses and 0<=m2<=5 and 0<=m3
                and m2+m3>0 and m3+max(0,n-3)*m2<=comb(n,2)
                and k in (2,3) and (m2 if k==2 else m3)>0
                and len(ids)==2*k-1 and len(set(ids))==len(ids)
                and all(0<=i<n for i in ids)):
            raise ArithmeticError("invalid spectrum row or bound")
        pos,neg=ids[:k],ids[k:]
        x=_vector(dim,S[-1],P[j])
        if any((sum(cols[i][c] for i in pos)-sum(cols[i][c] for i in neg)-x[c])%5
               for c in range(dim)):
            raise ArithmeticError("literal witness does not realize GF5 collision")
        counts[j]=(m2,m3)
        witnesses[j]=(tuple(sorted(pos)),tuple(sorted(neg+[n])))
    bad=tuple(j for j,(a,b) in enumerate(counts) if a+b)
    good=tuple(j for j,(a,b) in enumerate(counts) if not a+b)
    if len(bad)!=count:
        raise ArithmeticError("spectrum support mismatch")
    return dict(status="COMPLETE",counts=tuple(counts),forbidden=bad,allowed=good,
                witnesses=witnesses,total2=sum(a for a,b in counts),
                total3=sum(b for a,b in counts),projection_keys=keys,max_fibre=max_fibre,
                posting_visits=visits,projection_lookups=lookups,fibre_rows=fibres)
