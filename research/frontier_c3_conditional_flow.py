"""Exact conditional currents and deterministic conditional-expectation receipts."""
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import shutil
import subprocess

from frontier_c3_marginal_geometry import geometry_bounds
from frontier_c3_conflict_palette import palette
from frontier_c3_exceptional_mass import signs, flow_table, incidence_masks, components
from frontier_c3_anchored_motif_census import census

P=palette()
DEN=51**6
HERE=Path(__file__).resolve().parent


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:raise RuntimeError("g++ required")
    name="frontier_c3_conditional_flow"
    exe=Path(directory)/name
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/(name+".cpp")),
                    "-o",str(exe)],check=True,timeout=60,capture_output=True,text=True)
    return exe


def universe(result):
    if result["status"]!="COMPLETE" or result["weights"] is None:
        raise ValueError("complete weighted census required")
    out=[]
    for ids in result["motifs"]:
        for s,w in zip(signs(len(ids)),result["weights"][ids]):
            out.append((ids,s,w))
    return tuple(out)


def global_universe(program,dim,split,S,owner_cap=16):
    """Bounded complete all-anchor union, each event has unique maximum owner."""
    if type(owner_cap) is not int or len(S)>owner_cap or owner_cap>24:
        raise ValueError("small global owner cap")
    out=[]
    for n in range(1,len(S)+1):
        q=census(program,dim,split,S[:n])
        if q["status"]!="COMPLETE":return None
        out.extend(universe(q))
    return tuple(out)


def _prepare(dim,split,S,events,fixed,prefer,node_cap,solve_cap,event_cap,mode,pivot):
    S=tuple(tuple(s) for s in S);n=len(S)
    geometry_bounds(dim,split,S)
    fixed=dict(fixed or {})
    prefer=tuple(prefer if prefer is not None else (0,)*n)
    if (any(type(i) is not int or not 0<=i<n or type(j) is not int or not 0<=j<51 for i,j in fixed.items())
            or len(prefer)!=n or any(type(j) is not int or not 0<=j<51 for j in prefer)
            or any(type(x) is not int or not 0<=x<2**64 for x in (node_cap,solve_cap,event_cap))
            or type(pivot) is not int or not -1<=pivot<n or pivot in fixed):
        raise ValueError("conditional domain")
    events=tuple(events)
    if len(events)>event_cap:return None
    if len(events)>200_000:raise ValueError("event envelope")
    lines=[f"{n} {dim} {split} {mode} {pivot} {len(events)}",
           *(" ".join(map(str,s)) for s in S),
           " ".join(str(fixed.get(i,-1)) for i in range(n)),
           " ".join(map(str,prefer))]
    seen=set()
    for ids,s,w in events:
        if (len(ids) not in (4,6) or ids!=tuple(sorted(set(ids))) or min(ids)<0 or max(ids)>=n
                or s not in signs(len(ids)) or type(w) is not int or not 0<=w<=51**len(ids)
                or (ids,s) in seen or (pivot>=0 and pivot not in ids)):
            raise ValueError("literal signed event")
        seen.add((ids,s))
        masks=incidence_masks([S[i] for i in ids])
        if any(c.bit_count()<2 for c in masks) or len(components(len(ids),masks))!=1:
            raise ValueError("closed connected event required")
        lines.append(" ".join(map(str,(len(ids),sum(1<<j for j in s),w,*ids))))
    return S,events,fixed,prefer,"\n".join(lines)+"\n"


def _run(program,prep,caps,timeout):
    if prep is None:return ["UNKNOWN"]
    z=subprocess.run([str(program),*(str(x) for x in caps)],input=prep[-1],
                     check=True,capture_output=True,text=True,timeout=timeout)
    return z.stdout.splitlines()


def histogram(program,dim,split,S,event,fixed,pivot,node_cap=50_000_000,
              solve_cap=1,timeout=180):
    caps=(node_cap,solve_cap,1)
    prep=_prepare(dim,split,S,(event,),fixed,None,*caps,0,pivot)
    lines=_run(program,prep,caps,timeout)
    if lines==["UNKNOWN"]:return dict(status="UNKNOWN",counts=None)
    h=lines[0].split() if len(lines)==1 else []
    if len(h)!=55 or h[0]!="HIST":raise ArithmeticError("histogram header")
    nodes,solves,checks,*v=map(int,h[1:])
    f=sum(i not in fixed for i in event[0])
    if not (0<=nodes<=node_cap and solves==1<=solve_cap and checks>=0 and min(v)>=0
            and max(v)<=51**(f-1) and sum(v)<=51**f):
        raise ArithmeticError("histogram ledger")
    return dict(status="COMPLETE",counts=tuple(v),nodes=nodes,solves=solves,checks=checks)


def literal_final(S,events,assignment,leave=-1):
    """Independent literal GF5 evaluator. No certified old-prefix assumption."""
    total=0;by_pattern=[0]*51
    for ids,s,w in events:
        residual={}
        for j,i in enumerate(ids):
            if i==leave:continue
            sig=1 if j in s else -1
            for c,a in zip(S[i],P[assignment[i]]):
                residual[c]=(residual.get(c,0)+sig*a)%5
        if leave<0:
            total+=not any(residual.values())
        else:
            sig=1 if ids.index(leave) in s else -1
            if any(v for c,v in residual.items() if c not in S[leave]):continue
            p=tuple((-sig*residual.get(c,0))%5 for c in S[leave])
            if p in P:by_pattern[P.index(p)]+=1
    return tuple(by_pattern) if leave>=0 else total


def plan(program,dim,split,S,events,fixed=None,prefer=None,leave=-1,
         node_cap=1_000_000_000,solve_cap=1_000_000,event_cap=200_000,timeout=300):
    caps=(node_cap,solve_cap,event_cap)
    prep=_prepare(dim,split,S,events,fixed,prefer,*caps,1,leave)
    lines=_run(program,prep,caps,timeout)
    if lines==["UNKNOWN"]:return dict(status="UNKNOWN",assignment=None,steps=None,initial=None,final=None)
    S,events,fixed,prefer,_=prep;n=len(S)
    h=lines[0].split() if lines else []
    if len(h)!=7 or h[0]!="COMPLETE":raise ArithmeticError("plan header")
    initial,final,nodes,solves,checks,count=map(int,h[1:])
    if not (0<=final<=initial<=len(events)*DEN and 0<=nodes<=node_cap and 0<=solves<=solve_cap
            and checks>=0 and len(lines)==count+2 and 0<=count<=n-len(fixed)):
        raise ArithmeticError("plan ledger")
    a=lines[1].split()
    if len(a)!=n+1 or a[0]!="ASSIGN":raise ArithmeticError("assignment header")
    a=tuple(map(int,a[1:]))
    if (any(a[i]!=j for i,j in fixed.items()) or any(x!=-1 if i==leave else not 0<=x<51 for i,x in enumerate(a))):
        raise ArithmeticError("assignment domain")
    if not fixed and initial!=sum(w*51**(6-len(ids)) for ids,s,w in events):
        raise ArithmeticError("iid initial expectation")
    phi=initial;seen=set(fixed);steps=[]
    for line in lines[2:]:
        h=line.split()
        if len(h)!=56 or h[0]!="STEP":raise ArithmeticError("step header")
        i,j,before,after,*v=map(int,h[1:])
        if not (0<=i<n and i!=leave and i not in seen and 0<=j<51 and a[i]==j
                and before==phi and min(v)==after==v[j] and sum(v)==51*before
                and 0<=after<=before and j==(prefer[i] if v[prefer[i]]==after else v.index(after))):
            raise ArithmeticError("conditional expectation certificate")
        seen.add(i);phi=after;steps.append((i,j,before,after,tuple(v)))
    if phi!=final or any(a[i]!=prefer[i] for i in range(n) if i not in seen and i!=leave):
        raise ArithmeticError("final assignment ledger")
    literal=literal_final(S,events,a,leave)
    expected_final=Fraction(sum(literal),51) if leave>=0 else Fraction(literal)
    if Fraction(final,DEN)!=expected_final:raise ArithmeticError("independent terminal mass")
    return dict(status="COMPLETE",assignment=a,steps=tuple(steps),initial=Fraction(initial,DEN),
                final=expected_final,literal=literal,nodes=nodes,solves=solves,checks=checks,
                scope="SUPPLIED_COMPLETE_EVENT_UNIVERSE")


def brute_histogram(S,event,fixed,pivot,cap=200_000):
    """Independent direct palette enumeration, for small residual dimension."""
    from itertools import product
    ids,s,w=event;free=[i for i in ids if i not in fixed]
    if pivot not in free or 51**len(free)>cap:raise ValueError("literal cap")
    out=[0]*51
    for v in product(range(51),repeat=len(free)):
        a=[-1]*len(S)
        for i,j in fixed.items():a[i]=j
        for i,j in zip(free,v):a[i]=j
        if literal_final(S,(event,),a):out[a[pivot]]+=1
    return tuple(out)
