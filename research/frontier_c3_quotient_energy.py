"""Exact local GF5 palette spectrum and fibre marginal continuation bounds."""
from collections import Counter
from itertools import product, combinations
from math import comb, isqrt
from pathlib import Path
import shutil
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector

HERE=Path(__file__).resolve().parent
# squared eigenvalues represented as (a+b*sqrt(5))/2.
SPECTRUM={(5202,0):1,(327,13):8,(327,-13):8,(27,9):6,
          (27,1):24,(27,-1):24,(27,-7):12,(27,-9):6,(27,7):12,(2,0):24}


def spectral_certificate():
    """Exact character autocorrelations; no floating point eigensolver."""
    hist=Counter()
    for a,b,c in product(range(5),repeat=3):
        h=[0]*5
        for p in palette():
            h[(a*p[0]+b*p[1]+c*p[2])%5]+=1
        C=[sum(h[i]*h[(i+j)%5] for i in range(5)) for j in range(3)]
        hist[2*C[0]-C[1]-C[2],C[1]-C[2]]+=1
    if hist!=SPECTRUM:
        raise ArithmeticError("palette character census mismatch")
    # Largest nontrivial squared singular value is (327+13 sqrt(5))/2.
    # All other types have a<=327 and b<=13. 13 sqrt(5)<31.
    if not 13**2*5<31**2:
        raise ArithmeticError("integer spectral envelope")
    return dict(hist)


def fibre_bounds(a,b,c1,c2,c3,max1):
    """C_j=sum equality counts over j slots; exact H via IE through order 3."""
    if any(type(x) is not int or x<0 for x in (a,b,c1,c2,c3,max1)) or not (1<=a<=125 and 1<=b<=125):
        raise ValueError("literal nonempty fibre sizes required")
    ab=a*b
    if not (c1<=3*ab and c2<=3*ab and c3<=ab
            and max1<=ab and max1<=c1<=4*max1):
        raise ArithmeticError("invalid marginal moments")
    # lambda^2 < 179. Centered indicator norms on the two 125-vertex sides.
    delta=isqrt(179*a*(125-a)*b*(125-b))
    mean=51*ab
    spectral_upper=(mean+delta)//125
    spectral_lower=-((delta-mean)//125)
    trivial_upper=min(ab,51*a,51*b)
    trivial_lower=max(0,a*(b-74),b*(a-74))
    upper=min(trivial_upper,spectral_upper)
    lower=max(trivial_lower,spectral_lower)
    marginal_upper=min(upper,ab-max1,ab-c1+c2)
    marginal_lower=max(lower,ab-c1)
    exact=ab-c1+c2-c3
    if not 0<=marginal_lower<=exact<=marginal_upper<=upper<=trivial_upper:
        raise ArithmeticError("marginal/spectral enclosure failed")
    return dict(raw=ab,degree_upper=trivial_upper,spectral_upper=upper,
                spectral_lower=lower,marginal_upper=marginal_upper,
                marginal_lower=marginal_lower,exact=exact)


def aggregate(n,rows):
    """Raw full-support mass bounds, then exact cancellation of 2v2 overlap."""
    if type(n) is not int or n<0:
        raise ValueError("nonnegative prefix")
    totals={2:Counter(),3:Counter()}
    for k,a,b,c1,c2,c3,max1 in rows:
        if k not in totals:
            raise ValueError("order")
        q=fibre_bounds(a,b,c1,c2,c3,max1)
        totals[k].update(q)
        totals[k]["fibres"]+=1
    H2=totals[2]["exact"];H3=totals[3]["exact"]
    correction=max(0,n-3)*H2
    exact=H2+H3-correction
    if H3<correction:
        raise ArithmeticError("prefix overlap contradiction")
    # Full H2 from cheap singleton/pair marginals is used for every bound.
    upper={key:H2+totals[3][key]-correction for key in
           ("raw","degree_upper","spectral_upper","marginal_upper")}
    if not 0<=exact<=upper["marginal_upper"]<=upper["spectral_upper"]<=upper["degree_upper"]<=upper["raw"]:
        raise ArithmeticError("global continuation enclosure")
    return dict(orders={k:dict(v) for k,v in totals.items()},exact_mass=exact,
                correction=correction,upper=upper,
                guaranteed_allowed={k:max(0,51-v) for k,v in dict(upper,exact=exact).items()})


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:
        raise RuntimeError("g++ required; no skipped verification")
    exe=Path(directory)/"energy"
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",
                    str(HERE/"frontier_c3_quotient_energy.cpp"),"-o",str(exe)],
                   check=True,timeout=60,capture_output=True,text=True)
    return exe


def census(program,dim,supports,indices,subset_cap=200_000_000,
           matched_cap=10_000_000,timeout=180):
    S=tuple(tuple(s) for s in supports);I=tuple(indices);n=len(I)
    if (type(dim) is not int or not 4<=dim<=128 or not 1<=len(S)<=1025
            or n!=len(S)-1 or any(type(j) is not int or not 0<=j<51 for j in I)
            or any(type(b) is not int or not 0<=b<2**64 for b in (subset_cap,matched_cap))
            or len(set(map(frozenset,S)))!=len(S)):
        raise ValueError("bounded literal certified prefix required")
    for s in S:
        _vector(dim,s,palette()[0])
    data=f"{len(S)} {dim}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)+" ".join(map(str,I))+"\n"
    z=subprocess.run([str(program),str(subset_cap),str(matched_cap)],input=data,check=True,
                     timeout=timeout,capture_output=True,text=True)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:
        return dict(status="UNKNOWN",exact_mass=None,upper=None,guaranteed_allowed=None)
    head=lines[0].split() if lines else []
    if len(head)!=9 or head[0]!="COMPLETE":
        raise ArithmeticError("invalid marginal header")
    a,b,c,keys,fibre,hits,f2,f3=map(int,head[1:])
    if not ((a,b,c)==(n,comb(n,2),comb(n,3)) and a+b+c<=subset_cap
            and 0<=keys<=b and 0<=fibre<=125 and 0<=hits<=matched_cap
            and 0<=f2<=keys and 0<=f3<=keys and len(lines)==1+f2+f3):
        raise ArithmeticError("invalid marginal coverage")
    rows=tuple(tuple(map(int,line.split())) for line in lines[1:])
    if (any(len(row)!=7 for row in rows) or sum(row[0]==2 for row in rows)!=f2
            or sum(row[0]==3 for row in rows)!=f3
            or sum(row[1] if row[0]==2 else row[2] for row in rows)!=hits
            or sum(row[2] for row in rows if row[0]==2)>b
            or sum(row[1] for row in rows if row[0]==3)>b
            or sum(row[1] for row in rows if row[0]==2)>n
            or sum(row[2] for row in rows if row[0]==3)>c):
        raise ArithmeticError("invalid matched fibre ledger")
    return dict(aggregate(n,rows),status="COMPLETE",subsets=(a,b,c),matched_rows=hits,
                projection_keys=keys,max_fibre=fibre,rows=rows)
