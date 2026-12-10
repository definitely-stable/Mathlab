"""Exact conditional weights on a complete trusted signed-event universe.

The supplied event universe must come from the complete #906 census (or
an independent complete enumerator). Counts do not authenticate completeness.
"""
from fractions import Fraction
from pathlib import Path
from math import comb
import shutil
import subprocess

from frontier_c3_anchored_motif_census import census
from frontier_c3_exceptional_mass import signs, incidence_masks, components
from frontier_c3_marginal_geometry import geometry_bounds

HERE=Path(__file__).resolve().parent
TRIAL_CAP=400_000_000
EVENT_CAP=200_000
MAX_SMALL=16


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None: raise RuntimeError("g++ required")
    name="frontier_c3_conditional_motif_weights"
    out=Path(directory)/name
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/(name+".cpp")),
                    "-o",str(out)],check=True,timeout=60,capture_output=True,text=True)
    return out


def events_from(result):
    """Canonical event identities and exact unconditional count from #906."""
    if result["status"]!="COMPLETE" or result["weights"] is None:
        raise ValueError("complete weighted census required")
    if set(result["motifs"])!=set(result["weights"]):
        raise ArithmeticError("missing weighted motifs")
    rows=[]
    for ids in result["motifs"]:
        W=result["weights"][ids]
        if len(W)!=len(signs(len(ids))):
            raise ArithmeticError("missing signed weights")
        rows.extend((ids,s,w) for s,w in zip(signs(len(ids)),W))
    if sum((Fraction(w,51**len(ids)) for ids,_,w in rows),Fraction())!=result["expected"]:
        raise ArithmeticError("original expected mass mismatch")
    return tuple(rows)


def universe_small(program,dim,split,S):
    """Complete all-anchor universe, strictly bounded small construction."""
    S=tuple(tuple(s) for s in S)
    geometry_bounds(dim,split,S)
    if len(S)>MAX_SMALL: raise ValueError("small all-anchor envelope")
    out=[]
    for n in range(1,len(S)+1):
        q=census(program,dim,split,S[:n])
        if q["status"]!="COMPLETE": return None
        out.extend(events_from(q))
    return tuple(out)


def evaluate(program,dim,split,supports,events,fixed,pivot=None,
             trial_cap=TRIAL_CAP,event_cap=EVENT_CAP,timeout=180):
    S=tuple(tuple(s) for s in supports);F=tuple(fixed)
    geometry_bounds(dim,split,S)
    n=len(S)
    if (len(F)!=n or any(type(p) is not int or not -1<=p<51 for p in F)
            or (pivot is not None and (type(pivot) is not int or not 0<=pivot<n or F[pivot]!=-1))
            or type(trial_cap) is not int or not 0<=trial_cap<=TRIAL_CAP
            or type(event_cap) is not int or not 0<=event_cap<=EVENT_CAP
            or type(timeout) is not int or not 1<=timeout<=300):
        raise ValueError("bounded partial assignment and free pivot required")
    E=tuple(events)
    if len(E)>event_cap:
        return dict(status="UNKNOWN",reason="EVENT_CAP",expected=None,scores=None,rows=None,trials=0)
    seen=set();data=[str(len(E))];meta=[]
    for ids,plus,w in E:
        ids,plus=tuple(ids),tuple(plus);m=len(ids)
        if (m not in (4,6) or any(type(i) is not int or not 0<=i<n for i in ids)
                or ids!=tuple(sorted(set(ids))) or plus not in signs(m)
                or (ids,plus) in seen or type(w) is not int or not 0<=w<=51**m):
            raise ValueError("invalid or duplicate signed event")
        seen.add((ids,plus))
        masks=incidence_masks([S[i] for i in ids])
        if any(c.bit_count()<2 for c in masks) or len(components(m,masks))!=1:
            raise ValueError("nonclosed or disconnected event")
        f=sum(F[i]==-1 for i in ids)
        p=ids.index(pivot) if pivot in ids else -1
        data.append(f"{m} {sum(1<<j for j in plus)} {p}")
        data.extend(" ".join(map(str,S[i]+(F[i],))) for i in ids)
        meta.append((ids,plus,w,f,p))
    try:
        z=subprocess.run([str(program),str(trial_cap),str(event_cap)],
                         input="\n".join(data)+"\n",check=True,timeout=timeout,
                         capture_output=True,text=True)
    except subprocess.TimeoutExpired:
        return dict(status="UNKNOWN",reason="TIMEOUT",expected=None,scores=None,rows=None,trials=None)
    lines=z.stdout.splitlines();head=lines[0].split() if lines else []
    if len(head)==2 and head[0]=="UNKNOWN":
        if int(head[1])!=trial_cap or len(lines)!=1:
            raise ArithmeticError("invalid trial refusal")
        return dict(status="UNKNOWN",reason="TRIAL_CAP",expected=None,scores=None,rows=None,trials=trial_cap)
    if len(head)!=5 or head[0]!="COMPLETE":raise ArithmeticError("invalid conditional header")
    size,trials,leaves,peak=map(int,head[1:])
    if (size!=len(E) or len(lines)!=size+1 or not 0<=trials<=trial_cap
            or not 0<=leaves<=trials+2*size or not 0<=peak<=51**3):
        raise ArithmeticError("conditional ledger")
    rows=[];mass=Fraction();scores=[Fraction() for _ in range(51)] if pivot is not None else None
    for j,(line,(ids,plus,w,f,p)) in enumerate(zip(lines[1:],meta)):
        i,count,*hist=map(int,line.split())
        if (i!=j or not 0<=count<=min(w,51**f)
                or (f==len(ids) and count!=w)
                or len(hist)!=(51 if p>=0 else 0)):
            raise ArithmeticError("conditional count or identity mismatch")
        if p>=0 and (f<1 or sum(hist)!=count or any(not 0<=x<=51**(f-1) for x in hist)):
            raise ArithmeticError("conditional histogram")
        prob=Fraction(count,51**f);mass+=prob
        if scores is not None:
            if p<0:
                for k in range(51):scores[k]+=prob
            else:
                for k,x in enumerate(hist):scores[k]+=Fraction(x,51**(f-1))
        rows.append(dict(ids=ids,plus=plus,free=f,count=count,hist=tuple(hist)))
    if scores is not None and sum(scores,Fraction())!=51*mass:
        raise ArithmeticError("conditional expectation tower identity")
    return dict(status="COMPLETE",expected=mass,scores=None if scores is None else tuple(scores),
                rows=tuple(rows),trials=trials,leaves=leaves,peak=peak)


def derandomize(program,dim,split,S,events,trial_cap=TRIAL_CAP):
    """Greedy conditional expectation on a supplied complete small universe.

    All-owner validity is asserted only by the caller after independently
    checking that the universe is all-anchor and the final literal sums.
    """
    S=tuple(tuple(s) for s in S);E=tuple(events)
    if len(S)>MAX_SMALL or type(trial_cap) is not int or not 0<=trial_cap<=TRIAL_CAP:
        raise ValueError("bounded small construction")
    F=[-1]*len(S);trace=[];used=0
    mass=sum((Fraction(w,51**len(ids)) for ids,_,w in E),Fraction())
    initial=mass
    if mass>=1:
        return dict(status="NO_BOUND",initial=mass,indices=None,trace=(),trials=0)
    for i in range(len(S)):
        q=evaluate(program,dim,split,S,E,F,pivot=i,trial_cap=trial_cap-used)
        if q["status"]!="COMPLETE":
            return dict(status="UNKNOWN",initial=initial,indices=None,trace=None,trials=None)
        used+=q["trials"]
        if q["expected"]!=mass:raise ArithmeticError("conditional step mismatch")
        p=min(range(51),key=q["scores"].__getitem__)
        nxt=q["scores"][p]
        if nxt>mass:raise ArithmeticError("conditional expectation increased")
        F[i]=p;trace.append(dict(owner=i,pattern=p,before=mass,after=nxt))
        mass=nxt
    q=evaluate(program,dim,split,S,E,F,trial_cap=trial_cap-used)
    if q["status"]!="COMPLETE":
        return dict(status="UNKNOWN",initial=initial,indices=None,trace=None,trials=None)
    if q["expected"]!=0 or mass!=0:
        raise ArithmeticError("nonzero terminal event count")
    return dict(status="EVENTS_AVOIDED",initial=initial,indices=tuple(F),trace=tuple(trace),
                trials=used+q["trials"],final=mass)
