"""Complete anchored structural census, exact iid signed mass, fail-closed caps."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb, prod
from pathlib import Path
import shutil
import subprocess

from frontier_c3_marginal_geometry import geometry_bounds
from frontier_c3_geometric_mass import saturation
from frontier_c3_exceptional_mass import incidence_masks, components, signs, zero_sum_count, CLASSES

HERE=Path(__file__).resolve().parent


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:raise RuntimeError("g++ required")
    name="frontier_c3_anchored_motif_census"
    exe=Path(directory)/name
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/(name+".cpp")),
                    "-o",str(exe)],check=True,timeout=60,capture_output=True,text=True)
    return exe


def exhaustive(supports,subset_cap=2_000_000):
    """Independent literal subset oracle, no singleton-guided branching."""
    S=tuple(tuple(s) for s in supports);n=len(S)-1
    if sum(comb(n,k) for k in (3,5))>subset_cap:raise ValueError("oracle cap")
    masks=tuple(sum(1<<c for c in s) for s in S)
    out=[]
    for k in (3,5):
        for a in combinations(range(n),k):
            u=masks[n];r=0
            for i in a:r|=u&masks[i];u|=masks[i]
            if u!=r:continue
            ids=a+(n,)
            if len(components(k+1,incidence_masks([S[i] for i in ids])))==1:
                out.append(ids)
    return tuple(sorted(out))


def census(program,dim,split,supports,work_cap=100_000_000,motif_cap=200_000,
           orbit_cap=50_000_000,weighted=True,timeout=180):
    S=tuple(tuple(s) for s in supports);n=len(S)-1
    geometry_bounds(dim,split,S)
    if type(weighted) is not bool or any(type(x) is not int or not 0<=x<2**64
                                        for x in (work_cap,motif_cap,orbit_cap)):
        raise ValueError("bounded exact census")
    data=f"{len(S)} {dim} {split}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)
    z=subprocess.run([str(program),str(work_cap),str(motif_cap),str(orbit_cap),str(int(weighted))],
                     input=data,check=True,timeout=timeout,capture_output=True,text=True)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:
        return dict(status="UNKNOWN",motifs=None,weights=None,expected=None)
    h=lines[0].split() if lines else []
    if len(h)!=9 or h[0]!="COMPLETE":raise ArithmeticError("census header")
    nn,count,nodes,scans,orbits,pruned,closed,mode=map(int,h[1:])
    if not (nn==n and mode==int(weighted) and 0<=count<=motif_cap and len(lines)==count+1
            and min(nodes,scans,orbits,pruned,closed)>=0 and nodes+scans<=work_cap
            and orbits<=orbit_cap and pruned+closed<=nodes):
        raise ArithmeticError("census ledger")
    rows={};hist=Counter();classes=Counter();weights=Counter();potential=Counter()
    for line in lines[1:]:
        m,*a=map(int,line.split());ids=tuple(a[:m]);v=tuple(a[m:])
        if not (m in (4,6) and len(ids)==m and ids[-1]==n and ids==tuple(sorted(set(ids)))
                and min(ids)>=0 and ids not in rows and len(v)==(len(signs(m)) if weighted else 0)):
            raise ArithmeticError("motif identity")
        U=[S[i] for i in ids];masks=incidence_masks(U);q=len(masks)
        if any(c.bit_count()<2 for c in masks) or len(components(m,masks))!=1:
            raise ArithmeticError("invalid closed connected support")
        qp=len({c for s in U for c in s[:2]});ql=q-qp
        if max(qp,ql)>m:raise ArithmeticError("typed support bound")
        hkey=(m//2,qp,ql)
        hist[hkey]+=1
        bound=min(4**(3*m-q+1),prod(zero_sum_count(c.bit_count()) for c in masks))
        for j,s in enumerate(signs(m)):
            # Use the actual side containing anchor, not arbitrary sign convention.
            a=tuple(i for i in range(m) if (i in s)==(m-1 in s))
            b=tuple(i for i in range(m) if i not in a)
            t=saturation([U[i] for i in a],split);u=saturation([U[i] for i in b],split)
            key=(m//2,CLASSES[t],q)
            classes[key]+=1
            if weighted:
                w=v[j]
                if not 0<=w<=bound or (t!=u and w):raise ArithmeticError("signed flow bound")
                weights[key]+=w;potential[key]+=int(w>0)
        rows[ids]=v
    counts={k:sum(v for (order,_,_),v in hist.items() if order==k) for k in (2,3)}
    if (count!=sum(counts.values()) or orbits!=(15*counts[2]+202*counts[3] if weighted else 0)
            or any(counts[k]>comb(n,2*k-1) for k in (2,3))):
        raise ArithmeticError("census coverage ledger")
    expected=(sum((Fraction(v,51**(2*k)) for (k,_,_),v in weights.items()),Fraction(0))
              if weighted else None)
    return dict(status="COMPLETE",motifs=tuple(sorted(rows)),weights=rows if weighted else None,
                expected=expected,hist=dict(hist),classes=dict(classes),
                sign_weights=dict(weights) if weighted else None,
                positive_signs=dict(potential) if weighted else None,counts=counts,
                nodes=nodes,scans=scans,charged_work=nodes+scans,orbits=orbits,
                pruned=pruned,closed=closed)


def contains_events(census_result,event_result):
    """Prove every supplied literal realized event is in structural universe."""
    if census_result["status"]!="COMPLETE" or event_result["status"]!="COMPLETE":
        return False
    universe=set(census_result["motifs"])
    weights=census_result["weights"]
    if not universe and event_result["events"]:raise ArithmeticError("missing motif")
    for j,k,a,b in event_result["events"]:
        # Anchor is the final owner; not inferred from max realized old id.
        n=universe and next(iter(universe))[-1]
        ids=tuple(sorted(a+b+(n,)))
        if ids not in universe:raise ArithmeticError("missing realized motif")
        if weights is not None:
            s=tuple(i for i,x in enumerate(ids) if x in a+(n,))
            if 0 not in s:s=tuple(i for i in range(2*k) if i not in s)
            if weights[ids][signs(2*k).index(s)]<=0:raise ArithmeticError("zero realized weight")
    return True
