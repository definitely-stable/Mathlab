"""Joint typed codegree bound and adaptive exact projected marginal join."""
from collections import Counter
from math import comb
from pathlib import Path
import shutil
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector
from frontier_c3_quotient_energy import aggregate
from frontier_c3_marginal_geometry import geometry_bounds

HERE=Path(__file__).resolve().parent


def joint_bounds(dim,split,supports):
    """Coefficient-free joint low-key upper, using literal original owner loads."""
    S=tuple(tuple(s) for s in supports)
    old=geometry_bounds(dim,split,S);n=len(S)-1
    P=set(S[-1][:2]);L=set(S[-1][2:])
    A=[i for i,s in enumerate(S[:-1]) if P.intersection(s[:2])]
    B=[i for i,s in enumerate(S[:-1]) if L.intersection(s[2:])]
    d=Counter(c for s in S[:-1] for c in s)
    m=Counter((p,l) for s in S[:-1] for p in s[:2] for l in s[2:])
    aa=max(0,n-1)*len(set(A)&set(B))+len(A)*len(B)
    al=sum(d[l]-1 for i in A for l in S[i][2:])
    pa=sum(d[p]-1 for i in B for p in S[i][:2])
    mm=sum(comb(x,2) for x in m.values())
    joint=aa+al+pa+mm
    cap=min(old["low_cap"],comb(n,2),joint)
    M=max(m.values(),default=0)
    if sum(m.values())!=4*n or mm>2*n*max(0,M-1):
        raise ArithmeticError("mixed degree moment")
    return dict(old,M=M,anchor_point=len(A),anchor_line=len(B),
                anchor_both=len(set(A)&set(B)),anchor_anchor=aa,
                anchor_line_intersection=al,point_intersection_anchor=pa,
                mixed_second=mm,joint_cap=joint,low_joint_cap=cap,
                joint_visit_cap=6*old["K"]*comb(n,2)+old["D"]*cap+n)


def girth8_edge_envelope(a,b,e):
    """Integer consequence of no-C4/no-C6; girth itself is a premise."""
    if any(type(x) is not int or x<0 for x in (a,b,e)) or e>a*b:
        raise ValueError("simple bipartite graph sizes")
    return e<=8*max(a,b) or e**3<=128*a*a*b*b


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:
        raise RuntimeError("g++ required; no skipped verification")
    exe=Path(directory)/"marginal_codegrees"
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",
                    str(HERE/"frontier_c3_marginal_codegrees.cpp"),"-o",str(exe)],
                   check=True,timeout=60,capture_output=True,text=True)
    return exe


def census(program,dim,split,supports,indices,pair_cap=600_000,
           work_cap=2_000_000_000,matched_cap=10_000_000,timeout=180):
    S=tuple(tuple(s) for s in supports);I=tuple(indices);n=len(I)
    bound=joint_bounds(dim,split,S)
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
    if len(head)!=22 or head[0]!="COMPLETE":
        raise ArithmeticError("invalid typed marginal header")
    a,b,c,keys,fibre,hits,f2,f3,D,K,high,low,zero,visits,lookups,joined,M,baseline,low_visits,mixed,improved=map(int,head[1:])
    if not ((a,b,c)==(n,comb(n,2),comb(n,3)) and b<=pair_cap
            and 0<=keys<=b and 0<=fibre<=125 and 0<=hits<=matched_cap
            and 0<=f2<=keys and 0<=f3<=keys and len(lines)==1+f2+f3
            and (D,K,M)==(bound["D"],bound["K"],bound["M"])
            and min(high,low,zero,visits,lookups,joined)>=0
            and high+low+zero==keys and zero<=1 and low<=bound["low_joint_cap"]
            and 0<=visits<=baseline<=6*K*high+D*low+n*zero<=bound["joint_visit_cap"]
            and 0<=low_visits<=min(visits,D*low) and 0<=mixed<=low and 0<=improved<=high+low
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
                join_rows=joined,charged_work=visits+joined,visit_cap=bound["joint_visit_cap"],
                M=M,baseline_visits=baseline,low_visits=low_visits,mixed_covers=mixed,
                improved_targets=improved,joint_bounds=bound)


def gq_bounds(model):
    """Verify the typed load envelopes for the actual model's full source."""
    s,t=model["s"],model["t"]
    return dict(K=max(s+1,t+1),
                D=max((model["aP"]-1)*(t+1),(model["aL"]-1)*(s+1)))
