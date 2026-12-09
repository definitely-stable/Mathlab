"""Exact geometric HH mass, separate full disjoint spectrum by left saturation."""
from collections import defaultdict
from itertools import combinations
from math import comb
from pathlib import Path
import shutil
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector
from frontier_c3_marginal_geometry import geometry_bounds

HERE=Path(__file__).resolve().parent
CLASSES=("E","P","L","HH")


def saturation(supports,split):
    """Supports are the left owners including the proposed new owner."""
    S=tuple(supports);k=len(S)
    p={c for s in S for c in s if c<split};l={c for s in S for c in s if c>=split}
    return int(len(p)==2*k)+2*int(len(l)==2*k)


def source_girth8(supports,path_cap=2_000_000):
    """Check no C4/C6 in literal pair-label graph, or refuse on path budget."""
    if type(path_cap) is not int or path_cap<0:raise ValueError("path budget")
    S=tuple(tuple(s) for s in supports)
    P=defaultdict(set);L=defaultdict(set);edges=set()
    for s in S:
        p=tuple(sorted(s[:2]));l=tuple(sorted(s[2:]))
        if (p,l) in edges:raise ValueError("distinct edges required")
        edges.add((p,l));P[p].add(l);L[l].add(p)
    seen=set();work=0
    for p,l in edges:
        for q in L[l]-{p}:
            for m in P[p]-{l}:
                if work>=path_cap:return dict(status="UNKNOWN",paths=work)
                work+=1;key=(q,m)
                if key in edges or key in seen:return dict(status="CYCLE",paths=work)
                seen.add(key)
    return dict(status="GIRTH_AT_LEAST_8",paths=work)


def compile_native(directory,kind="partition"):
    if kind not in ("partition","classified"):raise ValueError("engine kind")
    cc=shutil.which("g++")
    if cc is None:raise RuntimeError("g++ required")
    name="frontier_c3_geometric_mass"+("_classified" if kind=="classified" else "")
    exe=Path(directory)/name
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/(name+".cpp")),
                    "-o",str(exe)],check=True,timeout=60,capture_output=True,text=True)
    return exe


def prepare(dim,split,supports,indices,caps):
    S=tuple(tuple(s) for s in supports);I=tuple(indices);n=len(I)
    bound=geometry_bounds(dim,split,S)
    if (n!=len(S)-1 or any(type(j) is not int or not 0<=j<51 for j in I)
            or any(type(b) is not int or not 0<=b<2**64 for b in caps)):
        raise ValueError("bounded literal certified prefix required")
    data=f"{len(S)} {dim} {split}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)+" ".join(map(str,I))+"\n"
    return S,I,n,bound,data


def partition_census(program,dim,split,supports,indices,left_cap=600_000,
                     work_cap=2_000_000_000,timeout=180):
    S,I,n,bound,data=prepare(dim,split,supports,indices,(left_cap,work_cap))
    z=subprocess.run([str(program),str(left_cap),str(work_cap)],input=data,check=True,
                     timeout=timeout,capture_output=True,text=True)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:return dict(status="UNKNOWN",orders=None,patterns=None)
    h=lines[0].split() if lines else []
    if len(h)!=5 or h[0]!="COMPLETE" or len(lines)!=54:
        raise ArithmeticError("partition header")
    nn,left,visits,extension=map(int,h[1:])
    if nn!=n or left!=n+comb(n,2) or left>left_cap or min(visits,extension)<0 or visits+extension>work_cap:
        raise ArithmeticError("partition budget")
    orders={}
    for k,line in zip((2,3),lines[1:3]):
        h=line.split()
        if len(h)!=14 or h[:2]!=["ORDER",str(k)]:raise ArithmeticError("order header")
        vals=tuple(map(int,h[2:]));counts=vals[:4]
        raw,disjoint,upper,H,M,max_raw,max_dis,max_compatible=vals[4:]
        if (min(vals)<0 or sum(counts)!=comb(n,k-1)
                or not M<=H<=raw or not M<=upper<=disjoint<=raw
                or upper>51*counts[3] or H>51*counts[3]
                or raw>counts[3]*max_raw or disjoint>counts[3]*max_dis
                or max_dis>max_raw or max_raw>(17 if k==2 else 1349)
                or max_compatible>min(51,max_raw) or H>counts[3]*max_compatible):
            raise ArithmeticError("partition order ledger")
        orders[k]=dict(left=dict(zip(CLASSES,counts)),structural_raw=raw,
                       structural_disjoint=disjoint,structural_upper=upper,
                       raw_exact=H,exact=M,max_raw=max_raw,max_disjoint=max_dis,
                       max_compatible=max_compatible)
    patterns=[]
    for j,line in enumerate(lines[3:]):
        h=line.split()
        if len(h)!=7 or h[:2]!=["PATTERN",str(j)]:raise ArithmeticError("pattern header")
        h2,m2,h3,m3,overlap=map(int,h[2:])
        if min(h2,m2,h3,m3,overlap)<0 or h2!=m2 or h3!=m3+overlap or m2>4 or overlap>max(0,n-3)*m2:
            raise ArithmeticError("saturated overlap ledger")
        patterns.append((h2,m2,h3,m3,overlap))
    for k,i in ((2,0),(3,2)):
        if sum(x[i] for x in patterns)!=orders[k]["raw_exact"] or sum(x[i+1] for x in patterns)!=orders[k]["exact"]:
            raise ArithmeticError("partition mass ledger")
    return dict(status="COMPLETE",orders=orders,patterns=tuple(patterns),
                visits=visits,extension_checks=extension,charged_work=visits+extension,
                left_total=left,K=bound["K"])


def classified_spectrum(program,dim,split,supports,indices,budget=2_000_000_000,timeout=180):
    S,I,n,bound,data=prepare(dim,split,supports,indices,(budget,))
    z=subprocess.run([str(program),str(budget)],input=data,check=True,timeout=timeout,
                     capture_output=True,text=True)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:return dict(status="UNKNOWN",counts=None,classes=None)
    h=lines[0].split() if lines else []
    if len(h)!=7 or h[0]!="COMPLETE":raise ArithmeticError("classified header")
    count,keys,fibre,visits,lookups,joined=map(int,h[1:])
    if not (0<=count<=51 and 0<=keys<=comb(n,2) and 0<=fibre<=125 and 0<=lookups<=visits
            and 0<=joined and visits+joined<=budget and len(lines)==count+1):
        raise ArithmeticError("classified work ledger")
    cols=[_vector(dim,s,palette()[j]) for s,j in zip(S,I)]
    counts=[(0,0)]*51;classes=[((0,)*4,(0,)*4)]*51;witnesses={}
    for line in lines[1:]:
        j,m2,m3,k,*rest=map(int,line.split());v=rest[:8];ids=rest[8:]
        if not (0<=j<51 and j not in witnesses and 0<=m2<=4 and 0<=m3 and m2+m3>0
                and m3+max(0,n-3)*m2<=comb(n,2) and k in (2,3)
                and len(v)==8 and min(v)>=0 and sum(v[:4])==m2 and sum(v[4:])==m3
                and len(ids)==2*k-1 and len(set(ids))==len(ids) and all(0<=i<n for i in ids)):
            raise ArithmeticError("classified row")
        pos,neg=ids[:k],ids[k:];x=_vector(dim,S[-1],palette()[j])
        t=saturation([S[i] for i in neg]+[S[-1]],split)
        if not v[4*(k-2)+t] or any((sum(cols[i][c] for i in pos)-sum(cols[i][c] for i in neg)-x[c])%5 for c in range(dim)):
            raise ArithmeticError("literal classified witness")
        counts[j]=(m2,m3);classes[j]=(tuple(v[:4]),tuple(v[4:]))
        witnesses[j]=(tuple(sorted(pos)),tuple(sorted(neg+[n])))
    return dict(status="COMPLETE",counts=tuple(counts),classes=tuple(classes),
                forbidden=tuple(witnesses),allowed=tuple(j for j in range(51) if j not in witnesses),
                witnesses=witnesses,charged_work=visits+joined)


def reconcile(partition,classified,girth=None):
    """Hybrid finite mass envelope. No inference from a partially run engine."""
    if partition["status"]!="COMPLETE" or classified["status"]!="COMPLETE":
        return dict(status="UNKNOWN",exact_mass=None,upper=None,guaranteed_allowed=None)
    orders={}
    for k in (2,3):
        q=partition["orders"][k]
        totals=tuple(sum(row[k-2][t] for row in classified["classes"]) for t in range(4))
        for j,row in enumerate(classified["classes"]):
            if row[k-2][3]!=partition["patterns"][j][2*(k-2)+1]:
                raise ArithmeticError("independent saturated spectrum mismatch")
        if totals[3]!=q["exact"]:raise ArithmeticError("saturated mass mismatch")
        K=partition["K"];P=3 if k==2 else 15
        caps=(51,min(51,P*K**k),min(51,P*K**k))
        for t in range(3):
            if totals[t]>caps[t]*q["left"][CLASSES[t]]:raise ArithmeticError("one-side structural bound")
        if girth is not None and girth.get("status")=="GIRTH_AT_LEAST_8" and q["max_raw"]>P*P-1:
            raise ArithmeticError("girth-eight matching bound")
        exception=sum(totals[:3])
        orders[k]=dict(q,classes=dict(zip(CLASSES,totals)),exception=exception,
                       hybrid_upper=exception+q["structural_upper"],
                       coefficient_free_upper=q["structural_upper"]+sum(caps[t]*q["left"][CLASSES[t]] for t in range(3)))
    exact=sum(sum(q["classes"].values()) for q in orders.values())
    upper=sum(q["hybrid_upper"] for q in orders.values())
    return dict(status="COMPLETE",orders=orders,exact_mass=exact,upper=upper,
                guaranteed_allowed=max(0,51-upper),actual_allowed=len(classified["allowed"]))
