"""Exact typed target join for marginal geometry; certified prefix is a premise."""
from collections import Counter
from math import comb
from pathlib import Path
import shutil
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector
from frontier_c3_quotient_energy import aggregate

HERE=Path(__file__).resolve().parent


def geometry_bounds(dim,split,supports):
    """Literal original typed supports, including the final new support."""
    S=tuple(tuple(s) for s in supports)
    if (type(dim) is not int or type(split) is not int or not 4<=dim<=128
            or not 2<=split<=dim-2 or not 1<=len(S)<=1025
            or len(set(map(frozenset,S)))!=len(S)):
        raise ValueError("distinct bounded typed supports required")
    for s in S:
        _vector(dim,s,palette()[0])
        if not (s[0]<split and s[1]<split and s[2]>=split and s[3]>=split):
            raise ValueError("two point and two line coordinates in that order")
    degrees=Counter(c for s in S[:-1] for c in s)
    pencils=Counter(tuple(sorted(s[i:i+2])) for s in S[:-1] for i in (0,2))
    n=len(S)-1
    D=max(degrees.values(),default=0);K=max(pencils.values(),default=0)
    return dict(D=D,K=K,low_cap=3*n*D,visit_cap=6*K*comb(n,2)+3*n*D*D+n)


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:
        raise RuntimeError("g++ required; no skipped verification")
    exe=Path(directory)/"marginal_geometry"
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",
                    str(HERE/"frontier_c3_marginal_geometry.cpp"),"-o",str(exe)],
                   check=True,timeout=60,capture_output=True,text=True)
    return exe


def census(program,dim,split,supports,indices,pair_cap=600_000,
           work_cap=2_000_000_000,matched_cap=10_000_000,timeout=180):
    S=tuple(tuple(s) for s in supports);I=tuple(indices);n=len(I)
    bound=geometry_bounds(dim,split,S)
    if (n!=len(S)-1 or any(type(j) is not int or not 0<=j<51 for j in I)
            or any(type(b) is not int or not 0<=b<2**64 for b in (pair_cap,work_cap,matched_cap))):
        raise ValueError("bounded literal certified prefix required")
    data=f"{len(S)} {dim} {split}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)+" ".join(map(str,I))+"\n"
    z=subprocess.run([str(program),str(pair_cap),str(work_cap),str(matched_cap)],
                     input=data,check=True,timeout=timeout,capture_output=True,text=True)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:
        return dict(status="UNKNOWN",exact_mass=None,upper=None,guaranteed_allowed=None)
    head=lines[0].split() if lines else []
    if len(head)!=17 or head[0]!="COMPLETE":
        raise ArithmeticError("invalid typed marginal header")
    a,b,c,keys,fibre,hits,f2,f3,D,K,high,low,zero,visits,lookups,joined=map(int,head[1:])
    if not ((a,b,c)==(n,comb(n,2),comb(n,3)) and b<=pair_cap
            and 0<=keys<=b and 0<=fibre<=125 and 0<=hits<=matched_cap
            and 0<=f2<=keys and 0<=f3<=keys and len(lines)==1+f2+f3
            and (D,K)==(bound["D"],bound["K"])
            and min(high,low,zero,visits,lookups,joined)>=0
            and high+low+zero==keys and zero<=1 and low<=bound["low_cap"]
            and visits<=6*K*high+D*low+n*zero<=bound["visit_cap"]
            and lookups<=visits and joined<=125*lookups and visits+joined<=work_cap):
        raise ArithmeticError("invalid typed coverage/work ledger")
    rows=tuple(tuple(map(int,line.split())) for line in lines[1:])
    if (any(len(row)!=7 for row in rows) or sum(row[0]==2 for row in rows)!=f2
            or sum(row[0]==3 for row in rows)!=f3
            or sum(row[1] if row[0]==2 else row[2] for row in rows)!=hits
            or sum(row[2] for row in rows if row[0]==2)>b
            or sum(row[1] for row in rows if row[0]==3)>b
            or sum(row[1] for row in rows if row[0]==2)>n
            or sum(row[2] for row in rows if row[0]==3)>c):
        raise ArithmeticError("invalid matched fibre ledger")
    return dict(aggregate(n,rows),status="COMPLETE",universe_subsets=(a,b,c),
                matched_rows=hits,projection_keys=keys,max_fibre=fibre,rows=rows,
                D=D,K=K,high=high,low=low,zero=zero,visits=visits,lookups=lookups,
                join_rows=joined,charged_work=visits+joined,visit_cap=bound["visit_cap"])


def gq_bounds(model):
    """Verify the typed load envelopes for the actual model's full source."""
    s,t=model["s"],model["t"]
    return dict(K=max(s+1,t+1),
                D=max((model["aP"]-1)*(t+1),(model["aL"]-1)*(s+1)))
