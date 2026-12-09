"""Double-high triple-coordinate cover and second-moment GQ work bound."""
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
import shutil
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector
from frontier_c3_quotient_energy import aggregate
from frontier_c3_marginal_codegrees import joint_bounds, girth8_edge_envelope, gq_bounds

HERE=Path(__file__).resolve().parent


def high_bounds(dim,split,supports):
    """Coefficient-free weighted triple-cover and mixed second-moment bounds."""
    S=tuple(tuple(s) for s in supports)
    z=joint_bounds(dim,split,S);n=len(S)-1
    d=Counter(c for s in S[:-1] for c in s)
    k=Counter(tuple(sorted(s[i:i+2])) for s in S[:-1] for i in (0,2))
    m=Counter((p,l) for s in S[:-1] for p in s[:2] for l in s[2:])
    t=Counter(x for s in S[:-1] for x in combinations(sorted(s),3))
    T2=sum(x*x for x in t.values())
    if sum(t.values())!=4*n:
        raise ArithmeticError("triple posting mass")
    weighted=0
    for x,v in t.items():
        p=[c for c in x if c<split];l=[c for c in x if c>=split]
        if len(p)==2:
            u,w=p;h=l[0]
            term=k[u,w]*d[h]+m[u,h]*d[w]+m[w,h]*d[u]
        else:
            u,w=l;h=p[0]
            term=k[u,w]*d[h]+m[h,u]*d[w]+m[h,w]*d[u]
        weighted+=v*(n*v+term)
    coarse=n*T2+4*n*z["D"]*(z["K"]+2*z["M"])
    if weighted>coarse:
        raise ArithmeticError("weighted cover bound")
    one=min(comb(n,2),6*n*z["D"])
    return dict(z,T2=T2,triple_keys=len(t),triple_cap=weighted,
                triple_coarse_cap=coarse,single_high_cap=one,
                high_visit_cap=weighted+6*z["K"]*one+z["D"]*z["low_joint_cap"]+n)


def no_c4_second_envelope(model,n):
    """Conditional on separately injective labels and simple C4-free incidence."""
    if type(n) is not int or not 0<=n<=len(model["flags"]):
        raise ValueError("prefix size")
    return 4*n+2*(model["aP"]*comb(model["aP"]-1,2)
                 +model["aL"]*comb(model["aL"]-1,2))


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:
        raise RuntimeError("g++ required; no skipped verification")
    exe=Path(directory)/"marginal_high_cover"
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",
                    str(HERE/"frontier_c3_marginal_high_cover.cpp"),"-o",str(exe)],
                   check=True,timeout=60,capture_output=True,text=True)
    return exe


def census(program,dim,split,supports,indices,pair_cap=600_000,
           work_cap=2_000_000_000,matched_cap=10_000_000,timeout=180,force_triple=False):
    S=tuple(tuple(s) for s in supports);I=tuple(indices);n=len(I)
    bound=high_bounds(dim,split,S)
    if (type(force_triple) is not bool or n!=len(S)-1 or any(type(j) is not int or not 0<=j<51 for j in I)
            or any(type(b) is not int or not 0<=b<2**64 for b in (pair_cap,work_cap,matched_cap))):
        raise ValueError("bounded literal certified prefix required")
    data=f"{len(S)} {dim} {split}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)+" ".join(map(str,I))+"\n"
    z=subprocess.run([str(program),str(pair_cap),str(work_cap),str(matched_cap),str(int(force_triple))],
                     input=data,check=True,timeout=timeout,capture_output=True,text=True)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:
        return dict(status="UNKNOWN",exact_mass=None,upper=None,guaranteed_allowed=None)
    head=lines[0].split() if lines else []
    if len(head)!=29 or head[0]!="COMPLETE":
        raise ArithmeticError("invalid typed marginal header")
    a,b,c,keys,fibre,hits,f2,f3,D,K,high,low,zero,visits,lookups,joined,M,baseline,low_visits,mixed,improved,parent_visits,hh,hh_visits,hh_parent,triple_visits,triple_chosen,T2=map(int,head[1:])
    if not ((a,b,c)==(n,comb(n,2),comb(n,3)) and b<=pair_cap
            and 0<=keys<=b and 0<=fibre<=125 and 0<=hits<=matched_cap
            and 0<=f2<=keys and 0<=f3<=keys and len(lines)==1+f2+f3
            and (D,K,M)==(bound["D"],bound["K"],bound["M"])
            and min(high,low,zero,visits,lookups,joined)>=0
            and high+low+zero==keys and zero<=1 and low<=bound["low_joint_cap"]
            and 0<=parent_visits<=baseline<=6*K*high+D*low+n*zero<=bound["joint_visit_cap"]
            and (force_triple or visits<=parent_visits)
            and 0<=hh<=high and high-hh<=bound["single_high_cap"]
            and 0<=triple_chosen<=hh and (not force_triple or triple_chosen==hh)
            and 0<=hh_visits<=triple_visits<=bound["triple_cap"]<=bound["triple_coarse_cap"]
            and (not force_triple or hh_visits==triple_visits)
            and T2==bound["T2"] and 0<=hh_parent<=parent_visits
            and visits+hh_parent==parent_visits+hh_visits
            and 0<=visits-hh_visits-low_visits-n*zero<=6*K*(high-hh)
            and visits<=bound["high_visit_cap"]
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
                improved_targets=improved,joint_bounds=bound,parent_visits=parent_visits,
                double_high=hh,double_high_visits=hh_visits,double_high_parent=hh_parent,
                triple_visits=triple_visits,triple_chosen=triple_chosen,T2=T2)

